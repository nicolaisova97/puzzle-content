"""Cheap, LOCAL puzzle-ability check — no API, runs before the (paid) vision
judge. Criterion #1 for this catalogue is "interesting to ASSEMBLE as a jigsaw",
so we reject images that would be boring or impossible to piece together:

  * too blurry / hazy  -> low variance-of-Laplacian (global sharpness);
  * big monochrome/flat zones -> many grid cells with little internal detail
    (cut the frame into a 6x8 = 48-piece grid, like a small puzzle);
  * near-monochrome -> too few distinct colour zones.

All metrics are plain Pillow + stdlib (no numpy/cv2). They are RELATIVE scores
calibrated on real batches, not physical units — tune the thresholds in config.
`grid_overlay` draws the judge's grid so the vision model can point at cells
whose pieces would be indistinguishable.
"""
from __future__ import annotations

import io

from PIL import ImageChops, ImageFilter, ImageStat, Image, ImageDraw

from . import config

_WORK_EDGE = 1200  # normalise long edge so metrics don't depend on resolution
_HP_RADIUS = 2     # high-pass = gray - GaussianBlur(radius)


def _norm(img: Image.Image) -> Image.Image:
    """Resize to a fixed long edge so sharpness is resolution-independent."""
    w, h = img.size
    scale = _WORK_EDGE / max(w, h)
    if scale < 1:
        img = img.resize((max(1, int(w * scale)), max(1, int(h * scale))))
    return img


def _detail(gray: Image.Image) -> float:
    """Local-detail energy: variance of a high-pass (grayscale minus its Gaussian
    blur). High on edges/texture, ~0 on flat areas. Gaussian blur replicates the
    border, so (unlike a convolution kernel on a small crop) there is no border
    artefact — this works on whole images AND on individual grid cells."""
    hp = ImageChops.difference(gray, gray.filter(
        ImageFilter.GaussianBlur(_HP_RADIUS)))
    return ImageStat.Stat(hp).var[0]


def color_zones(img: Image.Image, colors: int = 8, min_frac: float = 0.06) -> int:
    """How many distinct colour regions cover a meaningful share of the frame.
    A near-monochrome image (one big blue sky, one white snowfield) scores low."""
    small = img.resize((64, 96)).quantize(colors=colors, method=Image.MEDIANCUT)
    hist = small.histogram()
    total = sum(hist) or 1
    return sum(1 for c in hist if c / total >= min_frac)


def metrics(image_bytes: bytes) -> dict:
    img = _norm(Image.open(io.BytesIO(image_bytes)).convert("RGB"))
    gray = img.convert("L")
    sharp = _detail(gray)

    rows, cols = config.PUZZLE_GRID_ROWS, config.PUZZLE_GRID_COLS
    w, h = img.size
    flat = 0
    cell_vars = []
    for r in range(rows):
        for c in range(cols):
            box = (c * w // cols, r * h // rows,
                   (c + 1) * w // cols, (r + 1) * h // rows)
            cv = _detail(gray.crop(box))
            cell_vars.append(cv)
            if cv < config.PUZZLE_CELL_FLAT_DETAIL:
                flat += 1
    n = rows * cols
    return {
        "sharpness": round(sharp, 1),
        "flat_fraction": round(flat / n, 3),
        "flat_cells": flat,
        "cells": n,
        "color_zones": color_zones(img),
        "min_cell_detail": round(min(cell_vars), 1),
    }


def assess_puzzle(image_bytes: bytes, *, dry_run: bool = False) -> dict:
    """Metrics + a pass/fail verdict with human-readable reasons. In --dry-run the
    synthetic stub images aren't real renders, so skip the gate (pass) — the gate
    is only meaningful on genuine generated images."""
    if dry_run:
        return {"sharpness": round(config.PUZZLE_MIN_SHARPNESS * 2, 1),
                "flat_fraction": 0.0, "flat_cells": 0,
                "cells": config.PUZZLE_GRID_ROWS * config.PUZZLE_GRID_COLS,
                "color_zones": 8, "min_cell_detail": 0.0,
                "ok": True, "reasons": ["dry-run: puzzle check skipped"]}
    m = metrics(image_bytes)
    reasons = []
    if m["sharpness"] < config.PUZZLE_MIN_SHARPNESS:
        reasons.append(
            f"too soft/hazy (sharpness {m['sharpness']} < "
            f"{config.PUZZLE_MIN_SHARPNESS:g})")
    if m["flat_fraction"] > config.PUZZLE_MAX_FLAT_FRACTION:
        reasons.append(
            f"big flat zones ({m['flat_cells']}/{m['cells']} cells flat, "
            f"{m['flat_fraction']:.0%} > {config.PUZZLE_MAX_FLAT_FRACTION:.0%})")
    if m["color_zones"] < config.PUZZLE_MIN_COLOR_ZONES:
        reasons.append(
            f"near-monochrome ({m['color_zones']} colour zones < "
            f"{config.PUZZLE_MIN_COLOR_ZONES})")
    m["ok"] = not reasons
    m["reasons"] = reasons
    return m


def grid_overlay(image_bytes: bytes, rows: int | None = None,
                 cols: int | None = None) -> bytes:
    """Return PNG bytes of the image with a labelled grid drawn on top, so the
    vision judge can report which cells would have indistinguishable pieces."""
    rows = rows or config.JUDGE_GRID_ROWS
    cols = cols or config.JUDGE_GRID_COLS
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    d = ImageDraw.Draw(img)
    w, h = img.size
    line = (255, 0, 170)
    for c in range(1, cols):
        d.line([(c * w // cols, 0), (c * w // cols, h)], fill=line, width=3)
    for r in range(1, rows):
        d.line([(0, r * h // rows), (w, r * h // rows)], fill=line, width=3)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()
