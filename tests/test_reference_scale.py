"""Run from the repo root with uv run --with pillow --with pytest pytest -q."""

import subprocess
import sys
from pathlib import Path

import pytest
from PIL import Image, ImageOps

SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "skills"
    / "multipart-game-asset"
    / "scripts"
    / "reference-scale.py"
)


def run(source, output, **options):
    flags = {"top": 40, "bottom": 640, "height": 120, "step": 10, "unit": "mm"}
    flags.update(options)
    args = [item for k, v in flags.items() for item in (f"--{k}", str(v))]
    return subprocess.run(
        [sys.executable, SCRIPT, source, output, *args],
        check=False,
        capture_output=True,
        text=True,
    )


@pytest.fixture
def sheet(tmp_path):
    source = tmp_path / "input.png"
    image = Image.new("RGBA", (260, 700), (15, 23, 35, 0))
    image.paste((50, 80, 120, 200), (30, 40, 90, 641))
    image.paste((75, 120, 100, 255), (170, 40, 230, 641))
    image.save(source)
    return source


def test_both_rulers_and_original_pixels(sheet, tmp_path):
    review = tmp_path / "sheet.png"
    original_bytes = sheet.read_bytes()
    result = run(sheet, review)
    assert result.returncode == 0, result.stderr
    scale, unit, *_ = result.stdout.split()
    assert float(scale) == pytest.approx(120 / (640 - 40))
    assert unit == "mm/pixel"
    assert sheet.read_bytes() == original_bytes
    with Image.open(sheet) as source, Image.open(review) as chart:
        x = (chart.width - source.width) // 2
        y = (chart.height - source.height) // 2
        region = chart.crop((x, y, x + source.width, y + source.height))
        assert source.tobytes() == region.tobytes()
        paper = chart.getpixel((0, 0))
        for col in (x - 1, x + source.width):
            assert chart.getpixel((col, y + 40)) != paper
            assert chart.getpixel((col, y + 640)) != paper
            assert chart.getpixel((col, y + 340)) == paper
        for col in (x - y // 2, x + source.width + y // 2):
            assert chart.getpixel((col, y + 340)) != paper
            assert chart.getpixel((col, y + 345)) == paper


def test_fractional_step_and_partial_top_interval(sheet, tmp_path):
    output = tmp_path / "fractional.png"
    result = run(sheet, output, height=2.41, unit="m", step=0.2)
    assert result.returncode == 0, result.stderr
    with Image.open(output) as chart:
        x, y = (chart.width - 260) // 2, (chart.height - 700) // 2
        paper = chart.getpixel((0, 0))
        # Halfway to the 2.4 m mark, independent of the partial top interval.
        tick = y + 640 - round(600 * 1.2 / 2.41)
        assert chart.getpixel((x - y // 2, tick)) != paper
        assert chart.getpixel((x - 1, y + 40)) != paper


def test_uses_display_orientation_and_edge_rows(tmp_path):
    source = tmp_path / "rotated.jpg"
    exif = Image.Exif()
    exif[274] = 6
    Image.new("RGB", (480, 90), "blue").save(source, exif=exif)
    target = tmp_path / "rotated.png"
    result = run(source, target, top=0, bottom=479)
    assert result.returncode == 0, result.stderr
    with Image.open(source) as raw, Image.open(target) as chart:
        oriented = ImageOps.exif_transpose(raw).convert("RGBA")
        x, y = (chart.width - 90) // 2, (chart.height - 480) // 2
        assert chart.crop((x, y, x + 90, y + 480)).tobytes() == oriented.tobytes()


@pytest.mark.parametrize(
    "options",
    [
        {"top": -1},
        {"bottom": 700},
        {"bottom": 40},
        {"top": 641},
        {"height": 0},
        {"height": "nan"},
        {"step": "inf"},
        {"step": -2},
        {"step": 0.0001},
        {"unit": " "},
    ],
)
def test_invalid_scale_never_writes_output(sheet, tmp_path, options):
    output = tmp_path / "bad.png"
    assert run(sheet, output, **options).returncode == 2
    assert not output.exists()


def test_refuses_to_replace_input_or_existing_chart(sheet, tmp_path):
    output = tmp_path / "existing.png"
    output.write_bytes(b"keep")
    for path in (sheet, output):
        original = path.read_bytes()
        assert run(sheet, path).returncode == 2
        assert path.read_bytes() == original
