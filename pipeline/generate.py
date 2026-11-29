"""Image generation with a HARD per-run budget (USD + image count).

Raises BudgetExceeded the moment a generation would breach either cap, so a run
can never quietly overspend.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from . import config
from .providers import GenResult, ImageProvider


class BudgetExceeded(Exception):
    pass


@dataclass
class Budget:
    max_cost_usd: float = config.MAX_COST_USD
    max_images: int = config.MAX_IMAGES
    spent_usd: float = 0.0
    images: int = 0
    api_calls: int = 0  # generation + regeneration + QC calls counted by caller

    def guard_next(self, next_cost: float) -> None:
        if self.images + 1 > self.max_images:
            raise BudgetExceeded(
                f"image cap reached ({self.images}/{self.max_images})")
        if self.spent_usd + next_cost > self.max_cost_usd + 1e-9:
            raise BudgetExceeded(
                f"cost cap reached (${self.spent_usd:.3f}+${next_cost:.3f} "
                f"> ${self.max_cost_usd:.2f})")

    def record(self, cost: float) -> None:
        self.spent_usd += cost
        self.images += 1


def generate_image(provider: ImageProvider, spec, budget: Budget, *,
                   size: str = config.IMAGE_SIZE,
                   quality: str = config.IMAGE_QUALITY) -> GenResult:
    """Generate one image for `spec`, enforcing the budget first."""
    est = config.price_per_image(size=size, quality=quality) \
        if provider.key != "stub" else 0.0
    budget.guard_next(est)
    res = provider.generate(spec.positive, spec.negative, size=size,
                            quality=quality)
    budget.record(res.cost_usd)
    return res
