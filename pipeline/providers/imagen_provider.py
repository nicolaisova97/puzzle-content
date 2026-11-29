"""Google Imagen provider — STUB. Wire up once GOOGLE_API_KEY is added.

Kept as a thin placeholder so the pilot can A/B the same subjects across
providers later. It never runs without a key.
"""
from __future__ import annotations

import os

from .base import GenResult, ImageProvider


class ImagenImageProvider(ImageProvider):
    key = "imagen"

    def available(self) -> bool:
        return bool(os.environ.get("GOOGLE_API_KEY"))

    def generate(self, prompt: str, negative: str, *, size: str,
                 quality: str) -> GenResult:
        # TODO(pilot): call Google's Imagen API (google-genai). Imagen has a
        # native negative_prompt field — pass `negative` there, not folded in.
        raise NotImplementedError(
            "Imagen provider is a stub; add GOOGLE_API_KEY and implement generate().")
