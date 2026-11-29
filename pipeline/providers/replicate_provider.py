"""Replicate / Flux provider — STUB. Wire up once REPLICATE_API_TOKEN is added.

Lets the pilot compare Flux against OpenAI on identical subjects later.
"""
from __future__ import annotations

import os

from .base import GenResult, ImageProvider


class ReplicateImageProvider(ImageProvider):
    key = "replicate"

    def available(self) -> bool:
        return bool(os.environ.get("REPLICATE_API_TOKEN"))

    def generate(self, prompt: str, negative: str, *, size: str,
                 quality: str) -> GenResult:
        # TODO(pilot): call Replicate (e.g. black-forest-labs/flux-1.1-pro) with a
        # 2:3 aspect ratio; Flux supports a native negative prompt.
        raise NotImplementedError(
            "Replicate/Flux provider is a stub; add REPLICATE_API_TOKEN and "
            "implement generate().")
