"""Independent QR decoders, local OCR, and reproducible visual metrics."""
import re
import unicodedata
from functools import lru_cache

import cv2
import numpy as np
import zxingcpp
from PIL import Image, ImageOps
from rapidocr_onnxruntime import RapidOCR
from skimage.color import deltaE_ciede2000, rgb2lab
from skimage.metrics import structural_similarity

from .regions import load_masks

CONFIDENCE_MIN = 0.45
# Tuned on local controls only. See the methodology for units and limitations.
THRESHOLDS = {"rgb_changed": 8, "background_delta_e": 3.0, "lens_sharpness_ratio": 0.72}


def bgr(image):
    return np.asarray(image.convert("RGB"))[:, :, ::-1].copy()


def qr_decode(image, expected, crop=None):
    def both(view):
        gray = np.asarray(view.convert("L"))
        try:
            opencv = cv2.QRCodeDetector().detectAndDecode(gray)[0]
        except cv2.error:
            opencv = ""
        matches = zxingcpp.read_barcodes(gray, formats=zxingcpp.BarcodeFormat.QRCode)
        return {"opencv": [opencv] if opencv else [], "zxing_cpp": [item.text for item in matches]}, [
            [item.position.top_left.x, item.position.top_left.y] for item in matches
        ]

    read, positions = both(image)
    crop_read = both(image.crop(crop))[0] if crop is not None else None
    values = set(value for engine in read.values() for value in engine)
    crop_values = set(value for engine in (crop_read or {}).values() for value in engine)
    discovered = values | crop_values
    def interpretation(found):
        if not found:
            return "unreadable"
        if expected not in found:
            return "destination_changed"
        return "exact" if found == {expected} else "conflict"

    return {
        "full": read,
        "diagnostic_crop": crop_read,
        "full_exact": values == {expected},
        "full_both_exact": all(found == [expected] for found in read.values()),
        "native_full_status": interpretation(values),
        "native_crop_status": interpretation(crop_values) if crop_read is not None else None,
        "decoders_disagree": set(read["opencv"]) != set(read["zxing_cpp"]),
        "full_zxing_top_left": positions,
        "status": interpretation(discovered),
    }


@lru_cache(maxsize=2)
def reader(detect):
    return RapidOCR(use_text_det=detect, use_angle_cls=False, text_score=0,
                   intra_op_num_threads=2, inter_op_num_threads=1)


def normalized(value, field):
    clean = " ".join(unicodedata.normalize("NFKC", value).upper().split())
    if field == "subbrand":
        clean = clean.replace(" ", "")
    return clean


def cer(expected, found):
    if not expected:
        return None
    row = list(range(len(found) + 1))
    for i, first in enumerate(expected, 1):
        next_row = [i]
        for j, second in enumerate(found, 1):
            next_row.append(min(row[j] + 1, next_row[-1] + 1, row[j - 1] + (first != second)))
        row = next_row
    return round(row[-1] / len(expected), 4)


def field_ocr(image, fields, confidence_min=CONFIDENCE_MIN):
    result = {}
    for field in fields:
        name = field["id"]
        patch = ImageOps.expand(image.crop(field["box"]).convert("L"), border=10, fill=255)
        lines, _ = reader(False)(bgr(patch))
        raw = lines[0][1] if lines else ""
        confidence = round(float(lines[0][2]), 4) if lines else 0.0
        expected = normalized(field["text"], name)
        found = normalized(raw, name)
        numeric_expected = re.findall(r"[0-9]+", expected)
        numeric_found = re.findall(r"[0-9]+", found)
        matched_digits = numeric_found == numeric_expected if numeric_expected else None
        if not found:
            status = "missing_candidate"
        elif confidence < confidence_min:
            status = "review"
        elif found == expected:
            status = "exact"
        elif name == "price" and matched_digits:
            status = "review_currency_glyph"
        elif name in {"price", "time", "coupon"} and not numeric_found:
            status = "review"
        else:
            status = "different"
        result[name] = {
            "expected": field["text"], "ocr": raw, "confidence": confidence, "status": status,
            "cer": cer(expected, found), "numbers_match": matched_digits,
            "unexpected_numbers": numeric_found if matched_digits is False else [],
        }
    return result


def global_ocr(image, confidence_min=CONFIDENCE_MIN):
    lines, _ = reader(True)(bgr(image))
    return [{"text": line, "confidence": round(float(score), 4),
             "polygon": [[round(x, 1), round(y, 1)] for x, y in points]}
            for points, line, score in (lines or []) if float(score) >= confidence_min]


def normalize_image(image, size):
    """Contain on a fixed canvas without cropping or stretching. Track padding."""
    w, h = image.size
    scale = min(size[0] / w, size[1] / h)
    width, height = min(size[0], round(w * scale)), min(size[1], round(h * scale))
    view = image.convert("RGB")
    if view.size != (width, height):
        view = view.resize((width, height), Image.Resampling.LANCZOS)
    left, top = (size[0] - width) // 2, (size[1] - height) // 2
    canvas = Image.new("RGB", size, (127, 127, 127))
    canvas.paste(view, (left, top))
    return canvas, (left, top, left + width, top + height)


def visual_metrics(reference, candidate, truth, exclude=(), *, rgb_threshold=THRESHOLDS["rgb_changed"]):
    a, b = (np.asarray(img.convert("RGB")) for img in (reference, candidate))
    gray_a, gray_b = (cv2.cvtColor(img, cv2.COLOR_RGB2GRAY) for img in (a, b))
    _, ssim = structural_similarity(gray_a, gray_b, data_range=255, full=True)
    diff = np.abs(a.astype(np.int16) - b)
    delta = deltaE_ciede2000(rgb2lab(a), rgb2lab(b))
    edge_a, edge_b = (cv2.Laplacian(gray, cv2.CV_64F) for gray in (gray_a, gray_b))
    masks = load_masks(truth)
    protected = np.logical_not(np.logical_or.reduce([masks[name] for name in exclude])) if exclude else np.ones(gray_a.shape, bool)
    for name in ("brand", "subbrand", "experience", "coffee", "price", "time", "coupon", "cta", "arrow", "qr_quiet"):
        protected |= masks[name]
    masks["protected"] = protected
    metrics = {}
    for sample in truth["background_samples"]:
        x0, y0, x1, y1 = sample["box"]
        protected[y0:y1, x0:x1] = True
        metrics[sample["id"]] = {
            "mean_ciede2000": round(float(delta[y0:y1, x0:x1].mean()), 3),
            "mean_absolute_rgb": round(float(diff[y0:y1, x0:x1].mean()), 3),
            "candidate_rgb_median": np.median(b[y0:y1, x0:x1], axis=(0,1)).round(2).tolist(),
        }
    for name, mask in masks.items():
        if not mask.any():
            continue
        interior = cv2.erode(mask.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
        if not interior.any():
            interior = mask
        sharp_a, sharp_b = edge_a[interior].var(), edge_b[interior].var()
        metrics[name] = {
            "ssim": round(float(ssim[interior].mean()), 4),
            "mean_absolute_rgb": round(float(diff[mask].mean()), 3),
            "changed_pixel_pct": round(float((diff.max(axis=2)[mask] > rgb_threshold).mean() * 100), 3),
            "mean_ciede2000": round(float(delta[mask].mean()), 3),
            "laplacian_variance_original": round(float(sharp_a), 3),
            "laplacian_variance_candidate": round(float(sharp_b), 3),
            "sharpness_ratio": round(float(sharp_b / sharp_a), 3) if sharp_a > 0.01 else None,
        }
    return metrics, diff.max(axis=2), protected


def aligned_similarity(reference, candidate, content_box, protected):
    """Estimate whole-poster alignment using readable protected features only."""
    a, b = (cv2.cvtColor(np.asarray(image), cv2.COLOR_RGB2GRAY) for image in (reference, candidate))
    sift = cv2.SIFT_create(nfeatures=1800)
    mask = protected.astype(np.uint8) * 255
    source, a_desc = sift.detectAndCompute(a, mask)
    target, b_desc = sift.detectAndCompute(b, None)
    if a_desc is None or b_desc is None or len(b_desc) < 2:
        return {"status": "insufficient_matches"}
    pairs = [pair[0] for pair in cv2.BFMatcher().knnMatch(a_desc, b_desc, k=2)
             if len(pair) == 2 and pair[0].distance < 0.72 * pair[1].distance]
    if len(pairs) < 12:
        return {"status": "insufficient_matches"}
    a_pts = np.float32([source[p.queryIdx].pt for p in pairs])
    b_pts = np.float32([target[p.trainIdx].pt for p in pairs])
    matrix, inliers = cv2.estimateAffinePartial2D(b_pts, a_pts, ransacReprojThreshold=3)
    if matrix is None or inliers is None or int(inliers.sum()) < 12:
        return {"status": "insufficient_matches"}
    support = a_pts[inliers.ravel().astype(bool)]
    if (np.ptp(support, axis=0) < np.array(reference.size) / 4).any():
        return {"status": "matches_too_local"}
    width, height = reference.size
    valid = np.zeros(a.shape, dtype=np.uint8)
    x0, y0, x1, y1 = content_box
    valid[y0:y1, x0:x1] = 255
    coverage = cv2.warpAffine(valid, matrix, (width, height), flags=cv2.INTER_NEAREST)
    scoring = cv2.erode(coverage, np.ones((7,7), np.uint8), borderType=cv2.BORDER_CONSTANT, borderValue=0) > 0
    scoring &= protected
    if not scoring.any():
        return {"status": "no_valid_protected_overlap"}
    warp = cv2.warpAffine(b, matrix, (width, height), flags=cv2.INTER_LINEAR)
    _, ssim = structural_similarity(a, warp, data_range=255, full=True)
    return {"status": "aligned", "protected_ssim": round(float(ssim[scoring].mean()), 4),
            "protected_overlap_pct": round(100 * float(scoring.sum() / protected.sum()), 2),
            "candidate_to_reference_affine": matrix.round(5).tolist(), "matched_inliers": int(inliers.sum())}


def object_alignment(reference, candidate, truth):
    """Estimate position and scale for textured regions. Absence is reviewed by humans."""
    sift = cv2.SIFT_create(nfeatures=2000)
    gray = [np.asarray(img.convert("L")) for img in (reference, candidate)]
    points_b, desc_b = sift.detectAndCompute(gray[1], None)
    matcher = cv2.BFMatcher()
    masks = load_masks(truth)
    out = {}
    for name in ("camera", "lens", "metal", "cup", "handle", "saucer", "latte", "sun", "trees", "landscape", "lake"):
        points_a, desc_a = sift.detectAndCompute(gray[0], masks[name].astype(np.uint8) * 255)
        row = {"status": "human_review", "reference_features": len(points_a)}
        if desc_a is not None and desc_b is not None and len(desc_b) >= 2:
            matches = [pair[0] for pair in matcher.knnMatch(desc_a, desc_b, k=2)
                       if len(pair) == 2 and pair[0].distance < 0.74 * pair[1].distance]
            if len(matches) >= 6:
                src = np.float32([points_a[m.queryIdx].pt for m in matches])
                dst = np.float32([points_b[m.trainIdx].pt for m in matches])
                affine, inliers = cv2.estimateAffinePartial2D(src, dst, ransacReprojThreshold=3)
                if affine is not None and inliers is not None and inliers.sum() >= 6:
                    center = src[inliers.ravel().astype(bool)].mean(axis=0)
                    drift = affine[:, :2] @ center + affine[:, 2] - center
                    row.update(status="matched_features", inliers=int(inliers.sum()),
                               shift_xy_px=np.round(drift, 2).tolist(),
                               scale=round(float(np.linalg.norm(affine[:, 0])), 4))
        out[name] = row
    return out


def evaluate(reference, candidate, truth, protected_exclusions=(), with_objects=True, *, scoring=None):
    scoring = scoring or {}
    rgb_threshold = scoring.get("changed_rgb_threshold", THRESHOLDS["rgb_changed"])
    confidence_min = scoring.get("ocr_confidence_min", CONFIDENCE_MIN)
    norm, content_box = normalize_image(candidate, reference.size)
    visual, delta, protected = visual_metrics(reference, norm, truth, protected_exclusions, rgb_threshold=rgb_threshold)
    fields = field_ocr(norm, truth["fields"], confidence_min)
    old_symbols = global_ocr(norm, confidence_min)
    target = truth["qr"]["expected"]
    x0, y0, x1, y1 = content_box
    rx0, ry0, rx1, ry1 = truth["qr"]["quiet_box"]
    cw, ch = candidate.size
    native_box = (max(0, round((rx0-x0)*cw/(x1-x0))), max(0, round((ry0-y0)*ch/(y1-y0))),
                  min(cw, round((rx1-x0)*cw/(x1-x0))), min(ch, round((ry1-y0)*ch/(y1-y0))))
    crop = native_box if native_box[0] < native_box[2] and native_box[1] < native_box[3] else None
    qr = qr_decode(candidate, target, crop)
    diagnostic = qr_decode(norm, target, tuple(truth["qr"]["quiet_box"]))
    qr["native_crop_box"] = list(crop) if crop else None
    qr["registered_crop"] = diagnostic["diagnostic_crop"]
    qr["registered_decode_status"] = diagnostic["status"]
    discount = [line["text"] for line in old_symbols if re.search(r"\b[0-9]+\s*%\s*(?:OFF)?", line["text"], re.I)]
    report = {
        "native_size": list(candidate.size), "analysis_size": list(reference.size),
        "content_box": list(content_box), "protected_exclusions": list(protected_exclusions),
        "normalization": {"method": "contain_lanczos", "cropped_pixels": 0,
                          "padding_ltrb": [x0, y0, reference.width - x1, reference.height - y1]},
        "qr": qr, "fields": fields, "global_ocr": old_symbols, "regions": visual,
        "functional": {"price_digits_match": fields["price"]["numbers_match"],
                       "time_status": fields["time"]["status"], "coupon_status": fields["coupon"]["status"],
                       "discount_expected": None, "unexpected_discount_candidates": discount},
        "object_geometry": object_alignment(reference, norm, truth) if with_objects else {},
        "aligned_visual": aligned_similarity(reference, norm, content_box, protected) if with_objects else {},
        "human_review": {
            "status": "pending", "currency_sign": None, "missing_objects": [],
            "additional_objects": [], "shape_or_fine_detail_changes": [],
            "instruction_completion": None, "earlier_edits_retained": None, "unrelated_changes": None,
            "notes": [],
        },
    }
    return report, delta, protected
