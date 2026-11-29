"""Image + text helpers: warmth measurement, full/preview encoding, slugs."""
from __future__ import annotations

import io
import re
import unicodedata

from PIL import Image

from . import config


def slugify(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    text = re.sub(r"[^a-zA-Z0-9]+", "_", text).strip("_").lower()
    return re.sub(r"_+", "_", text)


def load_image(data: bytes) -> Image.Image:
    return Image.open(io.BytesIO(data)).convert("RGB")


def warmth(img: Image.Image) -> float:
    """Mean warmth in [-1, 1]: >0 warm (red/orange), <0 cool (blue). Computed as
    the average of (R - B) over a downscaled copy, normalised to [-1, 1]."""
    small = img.resize((64, 96))
    px = list(small.getdata())
    n = len(px)
    acc = sum((r - b) for r, g, b in px)
    return (acc / n) / 255.0


def dominant_hue_label(img: Image.Image) -> str:
    """A coarse colour label for the gallery (not stored in the catalogue)."""
    w = warmth(img)
    if w > config.WARMTH_WARM_CUTOFF:
        return "warm"
    if w < -config.WARMTH_WARM_CUTOFF:
        return "cool"
    return "neutral"


def encode_full(img: Image.Image, fmt: str = None) -> tuple[bytes, str]:
    fmt = (fmt or config.FULL_FORMAT).lower()
    buf = io.BytesIO()
    if fmt == "jpg":
        img.save(buf, format="JPEG", quality=90)
        return buf.getvalue(), "jpg"
    img.save(buf, format="WEBP", quality=90, method=6)
    return buf.getvalue(), "webp"


def encode_preview(img: Image.Image, max_side: int = None) -> bytes:
    max_side = max_side or config.PREVIEW_MAX
    p = img.copy()
    p.thumbnail((max_side, max_side))
    buf = io.BytesIO()
    p.save(buf, format="WEBP", quality=80, method=6)
    return buf.getvalue()
