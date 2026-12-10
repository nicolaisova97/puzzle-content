"""Provider registry. `get_provider(key)` returns a ready instance."""
from __future__ import annotations

from .base import GenResult, ImageProvider, ProviderRefused
from .imagen_provider import ImagenImageProvider
from .openai_provider import OpenAIImageProvider
from .replicate_provider import ReplicateImageProvider
from .stub_provider import StubImageProvider

_PROVIDERS = {
    "openai": OpenAIImageProvider,
    "imagen": ImagenImageProvider,
    "replicate": ReplicateImageProvider,
    "stub": StubImageProvider,
}


def get_provider(key: str, *, dry_run: bool = False) -> ImageProvider:
    """Return a provider instance. In --dry-run always use the offline stub."""
    if dry_run:
        return StubImageProvider()
    if key not in _PROVIDERS:
        raise ValueError(f"unknown image provider {key!r}; "
                         f"choose from {sorted(_PROVIDERS)}")
    return _PROVIDERS[key]()


__all__ = ["get_provider", "ImageProvider", "GenResult", "ProviderRefused"]
