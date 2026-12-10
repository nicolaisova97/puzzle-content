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


def dominant_tone_fraction(img: Image.Image, s_floor: int = 60,
                           v_black: int = 45, bins: int = 12) -> float:
    """Share of pixels in the single largest colour family. Families: black (dark),
    white/grey (unsaturated), else one of `bins` hue wedges. High = monochrome
    (one blue sky, one lilac wash, one white snowfield) → poor puzzle contrast."""
    hsv = img.resize((128, 192)).convert("HSV")
    fam: dict = {}
    for h, s, v in hsv.getdata():
        k = "black" if v < v_black else "gray" if s < s_floor else h * bins // 256
        fam[k] = fam.get(k, 0) + 1
    return max(fam.values()) / (sum(fam.values()) or 1)


def dark_fraction(img: Image.Image, v_black: int = 45) -> float:
    """Share of near-black pixels (HSV value < v_black). Recipe v2 wants dark
    zones under ~25% of the frame; this is surfaced as a flag, not a reject."""
    v = img.resize((128, 192)).convert("HSV").getchannel("V")
    data = v.getdata()
    return sum(1 for p in data if p < v_black) / (len(data) or 1)


def _cell_thumbs(img: Image.Image, rows: int, cols: int):
    """A small RGB thumbnail (feature vector) per grid cell, for twin detection."""
    w, h = img.size
    out = []
    for r in range(rows):
        for c in range(cols):
            box = (c * w // cols, r * h // rows,
                   (c + 1) * w // cols, (r + 1) * h // rows)
            thumb = img.crop(box).resize((8, 8))
            out.append([v / 255 for px in thumb.getdata() for v in px])
    return out


def twin_fraction(img: Image.Image, rows: int, cols: int) -> float:
    """Fraction of grid cells that have a near-TWIN elsewhere in the frame — i.e.
    pieces that would be hard to tell apart. For each cell, the distance to its
    most similar OTHER cell; a near-twin is one within PUZZLE_TWIN_DIST."""
    d = _cell_thumbs(img, rows, cols)
    n, dim = len(d), len(d[0])
    twins = 0
    for i in range(n):
        best = 1e9
        for j in range(n):
            if i == j:
                continue
            s = sum((a - b) * (a - b) for a, b in zip(d[i], d[j]))
            best = min(best, (s / dim) ** 0.5)
        if best < config.PUZZLE_TWIN_DIST:
            twins += 1
    return twins / n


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
        "twin_fraction": round(twin_fraction(img, rows, cols), 3),
        # Recipe v3.1: twins on a finer 12x16 grid too (data only, never rejects).
        "twin_fraction_fine": round(twin_fraction(
            img, config.PUZZLE_FINE_GRID_ROWS, config.PUZZLE_FINE_GRID_COLS), 3),
        "dominant_tone": round(dominant_tone_fraction(img), 3),
        "dark_fraction": round(dark_fraction(img), 3),
    }


def pieces_cap_from_metrics(m: dict) -> int:
    """Recipe v3.1++ SOFTER JUDGE: map "soft" puzzle-ability problems (twin halves,
    flat zones, a single dominant tone) to the HIGHEST max-pieces tier the picture
    can still carry, instead of rejecting it. A clean, varied image keeps the top
    tier (500); the more repetitive / flatter / more monochrome it is, the lower
    the cap steps down through 280 / 150 / 96 / 48. (A truly broken image — blurry
    or near-monochrome — is still hard-rejected in assess_puzzle, never sold at 48.)
    """
    twin = max(m.get("twin_fraction", 0.0), m.get("twin_fraction_fine", 0.0))
    dom = m.get("dominant_tone", 0.0)
    flat = m.get("flat_fraction", 0.0)
    cap = 500
    if twin > 0.50 or dom > 0.62 or flat > 0.12:
        cap = 280
    if twin > 0.65 or dom > 0.72 or flat > 0.20:
        cap = 150
    if twin > 0.78 or dom > 0.80 or flat > 0.28:   # old reject thresholds
        cap = 96
    if twin > 0.90 or dom > 0.90 or flat > 0.40:
        cap = 48
    return cap


def assess_puzzle(image_bytes: bytes, *, dry_run: bool = False) -> dict:
    """Metrics + a pass/fail verdict with human-readable reasons. Recipe v3.1++
    SOFTER JUDGE: the LOCAL gate hard-rejects ONLY genuine junk — a blurry/hazy
    render or a near-monochrome frame. "Soft" problems (twin halves, flat zones,
    a dominant tone) no longer reject; they are reported and feed `pieces_cap`
    (the recommended max-pieces tier). In --dry-run the synthetic stub images
    aren't real renders, so skip the gate (pass)."""
    if dry_run:
        return {"sharpness": round(config.PUZZLE_MIN_SHARPNESS * 2, 1),
                "flat_fraction": 0.0, "flat_cells": 0,
                "cells": config.PUZZLE_GRID_ROWS * config.PUZZLE_GRID_COLS,
                "color_zones": 8, "min_cell_detail": 0.0,
                "twin_fraction": 0.0, "twin_fraction_fine": 0.0,
                "dominant_tone": 0.0, "dark_fraction": 0.0, "pieces_cap": 500,
                "ok": True, "reasons": ["dry-run: puzzle check skipped"],
                "warnings": []}
    m = metrics(image_bytes)
    # Hard LOCAL rejects — obvious defects only.
    reasons = []
    if m["sharpness"] < config.PUZZLE_MIN_SHARPNESS:
        reasons.append(
            f"too soft/hazy (sharpness {m['sharpness']} < "
            f"{config.PUZZLE_MIN_SHARPNESS:g})")
    if m["color_zones"] < config.PUZZLE_MIN_COLOR_ZONES:
        reasons.append(
            f"near-monochrome ({m['color_zones']} colour zones < "
            f"{config.PUZZLE_MIN_COLOR_ZONES})")
    # Soft problems — warnings only now; they lower pieces_cap, never reject.
    warnings = []
    if m["flat_fraction"] > config.PUZZLE_MAX_FLAT_FRACTION:
        warnings.append(
            f"flat zones ({m['flat_cells']}/{m['cells']} cells flat, "
            f"{m['flat_fraction']:.0%}) — lowers max_pieces")
    if m["twin_fraction"] > config.PUZZLE_MAX_TWIN_FRACTION:
        warnings.append(
            f"pieces look alike ({m['twin_fraction']:.0%} of cells have a "
            f"near-twin) — lowers max_pieces")
    if m["dominant_tone"] > config.PUZZLE_MAX_DOMINANT_TONE:
        warnings.append(
            f"one tone dominates ({m['dominant_tone']:.0%} of the frame) "
            f"— lowers max_pieces")
    if m["dark_fraction"] > config.PUZZLE_MAX_DARK_FRACTION:
        warnings.append(
            f"dark-heavy ({m['dark_fraction']:.0%} of the frame near-black > "
            f"{config.PUZZLE_MAX_DARK_FRACTION:.0%})")
    m["pieces_cap"] = pieces_cap_from_metrics(m)
    m["ok"] = not reasons
    m["reasons"] = reasons
    m["warnings"] = warnings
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
