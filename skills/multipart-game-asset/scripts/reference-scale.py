# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow>=13"]
# ///
"""Add calibrated vertical rulers outside a registered reference image."""

import argparse
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

PAPER = "#f7f9fc"
INK = "#26374c"
ACCENT = "#005e82"


def dimensioned_copy(
    image: Image.Image, top: int, bottom: int, height: float, unit: str, step: float
) -> Image.Image:
    """Use two known rows, leaving the entire source rectangle untouched."""
    if not 0 <= top < bottom < image.height:
        raise ValueError("use 0 <= top < bottom < image height in pixels")
    if not math.isfinite(height) or height <= 0:
        raise ValueError("height must be finite and positive")
    if not math.isfinite(step) or not 0 < step <= height:
        raise ValueError("step must be finite, positive and at most the height")
    if not unit.strip() or not unit.isprintable() or len(unit) > 24:
        raise ValueError(
            "provide a visible, single-line unit label up to 24 characters"
        )

    span = bottom - top
    size = max(12, min(48, round(span / 44)))
    interval = span * (step / height)
    if interval < size * 1.5:
        raise ValueError("labels would overlap, use a larger step or a larger image")

    # Pin both endpoints even when the height is not a multiple of the step.
    # Work in source rows until the final translation into the padded canvas.
    values = [i * step for i in range(math.ceil(height / step))]
    marks = [(bottom - span * (value / height), value) for value in values]
    marks.append((top, height))
    font = ImageFont.load_default(size=size)
    ticks = []
    for row, value in marks:
        if value == 0 or value == height:
            label = f"{value:g} {unit}"
        elif row - top < size * 1.5:
            label = ""
        else:
            label = f"{value:g}"
        ticks.append((round(row), label))

    label_width = math.ceil(max(font.getlength(label) for _, label in ticks))
    margin = label_width + 3 * size
    canvas = Image.new(
        "RGBA", (image.width + 2 * margin, image.height + 2 * size), PAPER
    )
    canvas.paste(image, (margin, size))
    draw = ImageDraw.Draw(canvas)
    stroke = max(1, size // 10)
    for edge, direction in [(margin - 1, -1), (margin + image.width, 1)]:
        axis = edge + direction * size
        draw.line((axis, top + size, axis, bottom + size), fill=INK, width=stroke)
        if interval >= 25:
            for index in range(1, math.ceil(5 * (height / step))):
                y = size + round(bottom - index * interval / 5)
                if index % 5 and y > size + top + stroke:
                    draw.line((axis, y, axis - direction * (size // 3), y), fill=INK)
        for row, label in ticks:
            end = row in (top, bottom)
            color = ACCENT if end else INK
            y = size + row
            mark = edge if end else axis - direction * (2 * size // 3)
            draw.line((axis, y, mark, y), fill=color, width=stroke + int(end))
            draw.text(
                (axis + direction * (size // 2), y),
                label,
                anchor="rm" if direction < 0 else "lm",
                font=font,
                fill=color,
            )
    return canvas


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path, help="new PNG file")
    parser.add_argument(
        "--top", required=True, type=int, help="upper landmark row (0-based)"
    )
    parser.add_argument(
        "--bottom", required=True, type=int, help="lower landmark row at zero"
    )
    parser.add_argument(
        "--height", required=True, type=float, help="distance between landmarks"
    )
    parser.add_argument("--unit", required=True, help="unit label, e.g. mm, cm or m")
    parser.add_argument(
        "--step", required=True, type=float, help="major tick spacing in that unit"
    )
    args = parser.parse_args()
    if args.output.suffix.lower() != ".png":
        parser.error("output must be a new .png file")
    try:
        with Image.open(args.source) as source:
            image = ImageOps.exif_transpose(source).convert("RGBA")
        chart = dimensioned_copy(
            image, args.top, args.bottom, args.height, args.unit, args.step
        )
        with args.output.open("xb") as stream:
            chart.save(stream, format="PNG")
    except (OSError, ValueError) as error:
        parser.error(str(error))
    scale = args.height / (args.bottom - args.top)
    print(f"{scale:.10g} {args.unit}/pixel at source resolution")


if __name__ == "__main__":
    main()
