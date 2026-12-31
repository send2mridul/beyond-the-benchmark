"""Presentation copies and masks. Originals are opened read-only."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

BACKGROUND = "#f2eee5"
INK = "#172621"
MODEL_NAMES = ("Qwen-Image-3.5", "Nano Banana 2", "GPT Image 2")
WINDOWS_FONTS = Path("C:/Windows/Fonts")


def font(size, bold=False):
    choices = [WINDOWS_FONTS / ("segoeuib.ttf" if bold else "segoeui.ttf"),
               Path("/usr/share/fonts/truetype/dejavu") / ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")]
    for filename in choices:
        if filename.is_file():
            return ImageFont.truetype(str(filename), size)
    return ImageFont.load_default(size=size)


def fit_label(draw, label, max_width, size):
    while size > 18 and draw.textlength(label, font=font(size, True)) > max_width:
        size -= 2
    return font(size, True)


def comparison(images, labels, heading, descriptor, *, columns=None):
    if len(images) != len(labels) or not images:
        raise ValueError("Supply one label per image.")
    tile, height, gap, margin = 504, 896, 14, 40
    columns = min(columns or len(images), len(images))
    rows = (len(images) + columns - 1) // columns
    width = columns * tile + (columns - 1) * gap + 2 * margin
    panel_top = 256
    row_stride = height + 96
    page = Image.new("RGB", (width, panel_top + height + 32 + (rows - 1) * row_stride), BACKGROUND)
    draw = ImageDraw.Draw(page)
    draw.text((margin, 31), heading, fill=INK, font=fit_label(draw, heading, width - 2 * margin, 87))
    draw.text((margin, 139), descriptor, fill="#4c5d52", font=fit_label(draw, descriptor, width - 2 * margin, 35))
    boxes = []
    for i, (image, label) in enumerate(zip(images, labels)):
        row, column = divmod(i, columns)
        x = margin + column * (tile + gap)
        dy = row * row_stride
        draw.text((x + tile // 2, 215 + dy), label, fill=INK, anchor="mm", font=fit_label(draw, label, tile - 8, 52))
        if image is None:
            top = panel_top + dy
            draw.rectangle((x, top, x + tile - 1, top + height - 1), fill="#e4dfd5")
            draw.text((x + tile // 2, top + height // 2), "No completed image", fill=INK,
                      anchor="mm", font=font(29))
            boxes.append((x, top, x + tile, top + height))
            continue
        frame = image.convert("RGB")
        frame.thumbnail((tile, height), Image.Resampling.LANCZOS)
        # Upscale smaller model outputs using the same aspect ratio in this presentation copy.
        scale = min(tile / frame.width, height / frame.height)
        frame = frame.resize((round(frame.width * scale), round(frame.height * scale)), Image.Resampling.LANCZOS)
        left, top = x + (tile - frame.width) // 2, panel_top + dy + (height - frame.height) // 2
        page.paste(frame, (left, top))
        boxes.append((left, top, left + frame.width, top + frame.height))
    return page, boxes


def scale_width(image, width):
    return image.resize((width, round(image.height * width / image.width)), Image.Resampling.LANCZOS)


def scaled_box(box, source, resized):
    return tuple(round(value * size / old) for value, size, old in zip(box, resized.size * 2, source.size * 2))


def heatmap(delta, mask=None):
    intensity = np.clip(np.asarray(delta).astype(float) / 64, 0, 1)
    if mask is not None:
        intensity = np.where(mask, intensity, 0)
    rgb = np.stack((255 * intensity, 120 * intensity ** 1.7, 40 * intensity ** 3), axis=-1).astype(np.uint8)
    return Image.fromarray(rgb)


def zoom(reference, candidate, box, heading):
    a, b = (image.crop(box).convert("RGB") for image in (reference, candidate))
    width = max(320, a.width * 3)
    height = round(a.height * width / a.width)
    sheet = Image.new("RGB", (width * 2 + 60, height + 108), BACKGROUND)
    draw = ImageDraw.Draw(sheet)
    draw.text((20, 15), heading, fill=INK, font=fit_label(draw, heading, sheet.width - 40, 30))
    for i, (label, crop) in enumerate(zip(("Original", "Edited"), (a, b))):
        x = 20 + i * (width + 20)
        draw.text((x, 62), label, fill=INK, font=font(22, True))
        sheet.paste(crop.resize((width, height), Image.Resampling.LANCZOS), (x, 96))
    return sheet
