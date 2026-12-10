"""Pluggable image-generation providers.

A provider turns a (prompt, negative) pair into image bytes. OpenAI is wired now;
Imagen and Replicate/Flux are stubs so the pilot can compare the SAME subjects
across providers once their keys are added. Keys are read from env only.
"""
from __future__ import annotations

import abc
from dataclasses import dataclass


class ProviderRefused(Exception):
    """The provider declined to generate this ONE image (e.g. an OpenAI safety
    400, often a false positive). Not a bug and not a budget stop — the run skips
    this subject and carries on, so a single refusal never loses a whole batch."""


@dataclass
class GenResult:
    image_bytes: bytes
    mime: str  # e.g. "image/png"
    provider: str
    model: str
    cost_usd: float


class ImageProvider(abc.ABC):
    key: str = "base"

    @abc.abstractmethod
    def available(self) -> bool:
        """True if the provider can run (its API key / client is present)."""

    @abc.abstractmethod
    def generate(self, prompt: str, negative: str, *, size: str,
                 quality: str) -> GenResult:
        """Generate one image. Raises on failure."""
