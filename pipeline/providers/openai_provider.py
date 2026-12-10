"""OpenAI image provider (gpt-image-1 by default).

The prompt sent is the positive prompt with the negatives folded in as an
"Avoid:" clause, since the Images API has no separate negative field.
Reads OPENAI_API_KEY from the environment only — never logged or stored.
"""
from __future__ import annotations

import base64
import os

from .base import GenResult, ImageProvider, ProviderRefused
from .. import config


class OpenAIImageProvider(ImageProvider):
    key = "openai"

    def __init__(self, model: str | None = None):
        self.model = model or config.IMAGE_MODEL
        self._client = None

    def available(self) -> bool:
        return bool(os.environ.get("OPENAI_API_KEY"))

    def _client_or_raise(self):
        if self._client is None:
            from openai import OpenAI  # imported lazily so --dry-run needs no SDK
            self._client = OpenAI()  # reads OPENAI_API_KEY from env
        return self._client

    def generate(self, prompt: str, negative: str, *, size: str,
                 quality: str) -> GenResult:
        full = prompt
        if negative:
            full = f"{prompt}\n\nAvoid: {negative}."
        client = self._client_or_raise()
        try:
            resp = client.images.generate(
                model=self.model, prompt=full, size=size, quality=quality, n=1,
            )
        except Exception as e:  # noqa: BLE001 — classify by type below
            from openai import BadRequestError
            # A 400 means this ONE prompt was refused (usually the safety
            # system, often a false positive). Turn it into ProviderRefused so
            # the run skips this subject and keeps its other images, instead of
            # crashing and losing the whole batch. Other errors still propagate.
            if isinstance(e, BadRequestError):
                raise ProviderRefused(str(e)) from e
            raise
        b64 = resp.data[0].b64_json  # GPT-image models always return base64
        img = base64.b64decode(b64)
        return GenResult(
            image_bytes=img, mime="image/png", provider=self.key,
            model=self.model, cost_usd=self._cost(resp, size, quality),
        )

    def _cost(self, resp, size: str, quality: str) -> float:
        """Measured cost from image output tokens × the model's token rate;
        falls back to the conservative per-image estimate if usage is absent."""
        try:
            usage = getattr(resp, "usage", None)
            details = getattr(usage, "output_tokens_details", None)
            tokens = getattr(details, "image_tokens", None) \
                or getattr(usage, "output_tokens", None)
            if tokens:
                return tokens * config.output_token_rate(self.model)
        except Exception:
            pass
        return config.price_per_image(self.model, size, quality)
