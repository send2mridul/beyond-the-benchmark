"""Deterministic local mutations with labeled expected failures."""
from io import BytesIO

import cv2
import numpy as np
import qrcode
from PIL import Image, ImageDraw, ImageFont

from .presentation import WINDOWS_FONTS, font

WRONG_DESTINATION = "https://example.com/pixel-pier-control"


def replace_text(source, box, text):
    img = np.array(source.convert("RGB"))
    x0, y0, x1, y1 = box
    mask = np.zeros(img.shape[:2], np.uint8)
    gray = cv2.cvtColor(img[y0:y1, x0:x1], cv2.COLOR_RGB2GRAY)
    mask[y0:y1, x0:x1] = cv2.dilate((gray < 110).astype(np.uint8), np.ones((5, 5), np.uint8)) * 255
    changed = Image.fromarray(cv2.inpaint(img, mask, 5, cv2.INPAINT_TELEA))
    impact = WINDOWS_FONTS / "impact.ttf"
    face = ImageFont.truetype(str(impact), 100) if impact.is_file() else font(100, True)
    l, t, r, b = face.getbbox(text)
    glyph = Image.new("L", (r - l, b - t))
    ImageDraw.Draw(glyph).text((-l, -t), text, fill=255, font=face)
    glyph = glyph.resize((x1 - x0 - 8, y1 - y0 - 8), Image.Resampling.LANCZOS)
    changed.paste((11, 29, 15), (x0 + 4, y0 + 4), glyph)
    return changed


def controls(source, truth):
    fields = {field["id"]: field["box"] for field in truth["fields"]}
    yield "identical", source.copy(), None
    yield "price-189", replace_text(source, [247, 845, 476, 940], "189"), "price"
    yield "coupon-save30", replace_text(source, fields["coupon"], "SAVE30"), "coupon"
    yield "time-8am", replace_text(source, fields["time"], "8 AM"), "time"
    # The source has no printed percent. This control inserts a new erroneous claim.
    yield "unexpected-30-percent", replace_text(source, (73, 941, 198, 966), "30% OFF"), "discount"
    qr_box = tuple(truth["qr"]["quiet_box"])
    sym = truth["qr"]["symbol_box"]
    broken = source.copy()
    canvas = ImageDraw.Draw(broken)
    for x, y in ((sym[0], sym[1]), (sym[2] - 40, sym[1]), (sym[0], sym[3] - 40)):
        canvas.rectangle((x, y, x + 40, y + 40), fill="white")
    canvas.rectangle((430, 1010, 510, 1090), fill="white")
    yield "qr-corrupt", broken, "unreadable"
    wrong = source.copy()
    patch = qrcode.make(WRONG_DESTINATION, box_size=4, border=4).convert("RGB")
    ImageDraw.Draw(wrong).rectangle(qr_box, fill="white")
    wrong.paste(patch, ((qr_box[0] + qr_box[2] - patch.width) // 2, (qr_box[1] + qr_box[3] - patch.height) // 2))
    yield "qr-wrong-destination", wrong, "destination_changed"
    shifted = source.copy()
    ImageDraw.Draw(shifted).rectangle(qr_box, fill=(174, 191, 155))
    shifted.paste(source.crop(qr_box), (qr_box[0] + 30, qr_box[1] - 7))
    yield "qr-shift", shifted, "qr_shift"
    warming = source.copy()
    for sample in truth["background_samples"]:
        box = sample["box"]
        x = np.asarray(source.crop(box)).astype(np.int16) + np.array([10, -9, 8], dtype=np.int16)
        warming.paste(Image.fromarray(np.uint8(np.clip(x, 0, 255))), box[:2])
    yield "sage-color-drift", warming, "background_delta_e"
    blurred = source.copy()
    lens = np.zeros((source.height, source.width), np.uint8)
    shape = next(r for r in truth["regions"] if r["id"] == "lens")
    cv2.fillPoly(lens, [np.array(shape["polygons"][0], np.int32)], 255)
    blended_mask = Image.fromarray(cv2.GaussianBlur(lens, (11, 11), 0))
    fuzzy = Image.fromarray(cv2.GaussianBlur(np.asarray(source), (35, 35), 7))
    blurred.paste(fuzzy, (0, 0), blended_mask)
    yield "lens-blur", blurred, "lens_sharpness"
    jpeg = BytesIO()
    source.save(jpeg, format="JPEG", quality=80)
    yield "jpeg80", jpeg.getvalue(), "jpeg_format"
