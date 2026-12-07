"""Puzzle-ability check: textured images pass, flat/monochrome fail. Run:
`python -m pytest`."""
import colorsys
import io

from PIL import Image

from pipeline import puzzle_check as pc


def _png(img) -> bytes:
    b = io.BytesIO()
    img.save(b, format="PNG")
    return b.getvalue()


def _varied(w=600, h=900) -> bytes:
    """A good-puzzle proxy: every coarse region a DIFFERENT hue (distinct,
    non-twin cells, many colour zones) plus per-pixel jitter for sharpness."""
    img = Image.new("RGB", (w, h))
    px = img.load()
    block = 30
    for by in range(0, h, block):
        for bx in range(0, w, block):
            hue = ((bx // block) * 0.17 + (by // block) * 0.31) % 1.0
            r, g, b = (int(c * 255) for c in colorsys.hsv_to_rgb(hue, 0.7, 0.9))
            for y in range(by, min(by + block, h)):
                for x in range(bx, min(bx + block, w)):
                    j = (x * 97 + y * 53) % 60 - 30
                    px[x, y] = (max(0, min(255, r + j)),
                                max(0, min(255, g + j)),
                                max(0, min(255, b + j)))
    return _png(img)


def _flat(w=600, h=900, color=(120, 140, 170)) -> bytes:
    return _png(Image.new("RGB", (w, h), color))


def test_textured_image_passes():
    r = pc.assess_puzzle(_varied())
    assert r["ok"], r
    assert r["sharpness"] >= pc.config.PUZZLE_MIN_SHARPNESS
    assert r["flat_fraction"] <= pc.config.PUZZLE_MAX_FLAT_FRACTION
    assert r["twin_fraction"] <= pc.config.PUZZLE_MAX_TWIN_FRACTION
    assert r["dominant_tone"] <= pc.config.PUZZLE_MAX_DOMINANT_TONE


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
    src = _varied(400, 600)
    out = pc.grid_overlay(src)
    assert out[:8] == b"\x89PNG\r\n\x1a\n"
    assert Image.open(io.BytesIO(out)).size == Image.open(io.BytesIO(src)).size
