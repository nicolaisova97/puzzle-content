"""Offline stub provider for --dry-run: deterministic, API-free placeholder images.

It paints a detail-rich, text-free pattern whose average warmth is derived from
the requested palette hint embedded in the prompt (so the diversity check has
something real to measure). Zero cost, no network, no key.
"""
from __future__ import annotations

import hashlib
import io
import math

from PIL import Image

from .base import GenResult, ImageProvider


def _seed(s: str) -> int:
    return int(hashlib.sha256(s.encode("utf-8")).hexdigest(), 16)


class StubImageProvider(ImageProvider):
    key = "stub"

    def available(self) -> bool:
        return True

    def generate(self, prompt: str, negative: str, *, size: str,
                 quality: str) -> GenResult:
        w, h = (int(x) for x in size.lower().split("x"))
        seed = _seed(prompt)
        warm = "palette: warm" in prompt.lower()
        # Base hue per seed; warm palettes bias toward orange, others toward blue.
        base = (seed % 360)
        img = Image.new("RGB", (w, h))
        px = img.load()
        step = 24  # coarse grid → cheap but detail-rich enough for puzzle/QC
        for by in range(0, h, step):
            for bx in range(0, w, step):
                hue = (base + bx // step * 13 + by // step * 7) % 360
                if warm:
                    r, g, b = 210, 150, 70
                else:
                    r, g, b = _hsv(hue, 0.5, 0.75)
                for y in range(by, min(by + step, h)):
                    for x in range(bx, min(bx + step, w)):
                        jitter = (x * 131 + y * 57 + seed) % 40 - 20
                        px[x, y] = (_c(r + jitter), _c(g + jitter), _c(b + jitter))
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        return GenResult(image_bytes=buf.getvalue(), mime="image/png",
                         provider=self.key, model="stub", cost_usd=0.0)


def _c(v: float) -> int:
    return max(0, min(255, int(v)))


def _hsv(h: float, s: float, v: float):
    c = v * s
    x = c * (1 - abs((h / 60) % 2 - 1))
    m = v - c
    r, g, b = {
        0: (c, x, 0), 1: (x, c, 0), 2: (0, c, x),
        3: (0, x, c), 4: (x, 0, c), 5: (c, 0, x),
    }[int(h // 60) % 6]
    return (r + m) * 255, (g + m) * 255, (b + m) * 255
