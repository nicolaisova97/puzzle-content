"""Deterministic pricing for a generated batch.

About PAID_FRACTION of each batch becomes PAID; the price is chosen by a "wow"
score (visual richness + AI quality), so the best few are paid and the rest are
free. The choice is fully deterministic (stable sort, id tie-break) so the same
batch always prices the same way.

Tiers: the single best half of the paid set costs PRICE_HIGH, the rest PRICE_LOW.
"""
from __future__ import annotations

import os

PAID_FRACTION = float(os.environ.get("PAID_FRACTION", "0.2"))
PRICE_HIGH = int(os.environ.get("PRICE_HIGH", "150"))
PRICE_LOW = int(os.environ.get("PRICE_LOW", "120"))


def wow_score(entry: dict) -> float:
    """A deterministic 'wow' score from signals on an accepted entry: the AI
    quality score plus visual richness (many colour zones, distinguishable
    pieces, not monochrome, sharp). Works with whatever is present — for a
    back-fill with no AI score it falls back to the puzzle metrics alone."""
    qc = entry.get("_qc") or {}
    pz = entry.get("_puzzle") or {}
    score = (qc.get("score") or 0) / 10.0                 # 0..1
    zones = min(pz.get("color_zones", 0), 8) / 8.0         # 0..1
    distinct = 1.0 - min(max(pz.get("twin_fraction", 0.0), 0.0), 1.0)
    not_mono = 1.0 - min(max(pz.get("dominant_tone", 0.0), 0.0), 1.0)
    sharp = min(pz.get("sharpness", 0.0), 500.0) / 500.0   # 0..1
    # AI score dominates when present; richness breaks ties / drives back-fill.
    return round(2.0 * score + zones + distinct + not_mono + 0.5 * sharp, 4)


def assign_prices(scored: list[tuple[str, float]],
                  fraction: float = PAID_FRACTION) -> dict[str, int]:
    """Map id -> price. `scored` is (id, wow). ~`fraction` of them are paid; the
    best half of the paid set is PRICE_HIGH, the rest PRICE_LOW; others 0."""
    n = len(scored)
    if n == 0:
        return {}
    paid_n = round(fraction * n)
    ranked = sorted(scored, key=lambda x: (-x[1], x[0]))   # wow desc, id asc
    paid = ranked[:paid_n]
    high_n = (len(paid) + 1) // 2                          # ceil(half) at top tier
    prices: dict[str, int] = {}
    for i, (id_, _) in enumerate(paid):
        prices[id_] = PRICE_HIGH if i < high_n else PRICE_LOW
    return prices


def apply_prices(entries: list[dict]) -> None:
    """In place: set `price` on a batch of accepted entries using their
    wow_score. A price means a COIN purchase, never Pro — so flags.isPro is
    always False (there is no Pro-only content; the app treats a priced isPro
    item as a coin purchase anyway, but the catalog shouldn't claim Pro)."""
    prices = assign_prices([(e["id"], wow_score(e)) for e in entries])
    for e in entries:
        e["price"] = prices.get(e["id"], 0)
        e.setdefault("flags", {})["isPro"] = False
