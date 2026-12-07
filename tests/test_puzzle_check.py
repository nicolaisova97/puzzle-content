"""Puzzle-ability check: textured images pass, flat/monochrome fail. Run:
`python -m pytest`."""
import io

from PIL import Image

from pipeline import puzzle_check as pc


def _png(img) -> bytes:
    b = io.BytesIO()
    img.save(b, format="PNG")
    return b.getvalue()


def _noise(w=600, h=900) -> bytes:
    """High-frequency colour noise: sharp, no flat zones, many colour zones."""
    bands = [Image.effect_noise((w, h), 90) for _ in range(3)]
    return _png(Image.merge("RGB", bands))


def _flat(w=600, h=900, color=(120, 140, 170)) -> bytes:
    return _png(Image.new("RGB", (w, h), color))


def test_textured_image_passes():
    r = pc.assess_puzzle(_noise())
    assert r["ok"], r
    assert r["sharpness"] >= pc.config.PUZZLE_MIN_SHARPNESS
    assert r["flat_fraction"] <= pc.config.PUZZLE_MAX_FLAT_FRACTION


def test_flat_image_fails():
    r = pc.assess_puzzle(_flat())
    assert not r["ok"]
    # A solid colour is both too soft AND all-flat.
    assert r["flat_fraction"] > pc.config.PUZZLE_MAX_FLAT_FRACTION
    assert r["sharpness"] < pc.config.PUZZLE_MIN_SHARPNESS


def test_monochrome_has_few_zones():
    assert pc.color_zones(Image.new("RGB", (64, 96), (20, 20, 20))) \
        < pc.config.PUZZLE_MIN_COLOR_ZONES


def test_dry_run_skips():
    r = pc.assess_puzzle(_flat(), dry_run=True)
    assert r["ok"] and "skipped" in r["reasons"][0]


def test_grid_overlay_is_png_same_size():
    src = _noise(400, 600)
    out = pc.grid_overlay(src)
    assert out[:8] == b"\x89PNG\r\n\x1a\n"
    assert Image.open(io.BytesIO(out)).size == Image.open(io.BytesIO(src)).size
