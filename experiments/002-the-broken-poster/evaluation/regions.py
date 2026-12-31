"""Original integrity, hand-traced regions, and source measurements."""
import hashlib
import json
from pathlib import Path
from graphlib import TopologicalSorter

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFont
from skimage.color import rgb2lab

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "fixtures"
ORIGINAL = FIXTURES / "original.png"
MANIFEST = FIXTURES / "ground_truth.json"


def sha256(payload):
    return hashlib.sha256(payload).hexdigest()


def ground_truth(version=None):
    truth = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if version:
        path = ROOT / "protocols" / version / "masks.json"
        if path.is_file():
            truth["edit_scopes"] = json.loads(path.read_text(encoding="utf-8"))["regions"]
    return truth


def verify_original(path=ORIGINAL):
    expected = ground_truth()["source"]
    raw = path.read_bytes()
    if len(raw) != expected["bytes"] or sha256(raw) != expected["sha256"]:
        raise ValueError("Original poster integrity check failed. Restore the exact fixture bytes.")
    with Image.open(path) as image:
        if (image.size, image.mode, image.format) != (
            (expected["width"], expected["height"]), expected["mode"], expected["format"]
        ):
            raise ValueError("Original poster format differs from its manifest.")
        image.verify()
    return expected


def region_shapes(truth):
    for field in truth["fields"]:
        x0, y0, x1, y1 = field["box"]
        yield field["id"], [[(x0, y0), (x1 - 1, y0), (x1 - 1, y1 - 1), (x0, y1 - 1)]]
    for region in truth["regions"]:
        yield region["id"], region["polygons"]


def make_masks(truth):
    source = truth["source"]
    masks = {}
    for name, polygons in region_shapes(truth):
        image = Image.new("L", (source["width"], source["height"]))
        for polygon in polygons:
            ImageDraw.Draw(image).polygon([tuple(point) for point in polygon], fill=255)
        masks[name] = image
    for background, foreground in {
        "sky": ("brand", "subbrand", "sun", "trees", "landscape"),
        "ground": ("experience", "coffee", "price", "time", "coupon", "cta", "arrow", "qr_quiet"),
    }.items():
        for name in foreground:
            masks[background] = ImageChops.subtract(masks[background], masks[name])
    scopes = truth.get("edit_scopes", {})
    order = TopologicalSorter({name: (*region.get("include", ()), *region.get("subtract", ()))
                               for name, region in scopes.items()})
    for name in order.static_order():
        if name in masks:
            continue
        region = scopes[name]
        image = Image.new("L", (source["width"], source["height"]))
        for polygon in region.get("polygons", []):
            ImageDraw.Draw(image).polygon([tuple(point) for point in polygon], fill=255)
        for component in region.get("include", []):
            image = ImageChops.lighter(image, masks[component])
        for component in region.get("subtract", []):
            image = ImageChops.subtract(image, masks[component])
        masks[name] = image
    yield from masks.items()


def load_masks(truth):
    return {name: np.asarray(mask) > 0 for name, mask in make_masks(truth)}


def measure_colors(image, truth):
    measurements = {}
    for sample in truth["background_samples"]:
        values = np.asarray(image.crop(sample["box"]).convert("RGB"))
        rgb = np.median(values, axis=(0, 1))
        lab = rgb2lab(rgb.reshape(1, 1, 3) / 255)[0, 0]
        measurements[sample["id"]] = {
            "median_rgb": rgb.round(2).tolist(),
            "lab_d65": lab.round(3).tolist(),
        }
    return measurements


def make_overlay(image, truth):
    """Use a numbered legend so compact text fields stay readable."""
    width, height = image.size
    page = Image.new("RGB", (width + 300, height), "#111923")
    page.paste(image, (0, 0))
    draw = ImageDraw.Draw(page)
    font = ImageFont.load_default(size=17)
    small = ImageFont.load_default(size=13)
    colors = ("#00e0da", "#ffd270", "#f48fc3", "#a1d3ff", "#f7ff95")
    labels = {r["id"]: r["label"] for r in truth["regions"]}
    draw.text((width + 20, 20), "Pixel Pier region map", fill="#f6f4ea", font=font)
    for index, (name, polygons) in enumerate(region_shapes(truth), 1):
        color = colors[(index - 1) % len(colors)]
        for polygon in polygons:
            draw.line([tuple(point) for point in polygon] + [tuple(polygon[0])], width=2, fill=color)
        x, y = max(0, min(p[0] for p in polygons[0])), max(0, min(p[1] for p in polygons[0]))
        draw.rectangle((x, y, x + 23, y + 18), fill="#111923", outline=color)
        draw.text((x + 3, y + 2), f"{index:02}", fill=color, font=small)
        draw.text((width + 20, 32 + index * 39), f"{index:02}  {labels.get(name, name)}", fill=color, font=font)
    draw.text((width + 20, height - 64), "Hand-traced regions · not segmentation", fill="#bfcbd7", font=small)
    return page
