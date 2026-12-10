"""Writes catalogue entries in the SnapPuzzle app format (schema
snappuzzle.catalog/1), plus diversity metadata (style/palette/time) that the app
ignores today but can use for filters later.
"""
from __future__ import annotations

import json

from . import config

SCHEMA = "snappuzzle.catalog/1"
# Public base the app prepends to the relative file paths (GitHub Pages root).
BASE_URL = "https://nicolaisova97.github.io/puzzle-content/"


def entry(spec, qc: dict, *, full_rel: str, thumb_rel: str, entry_id: str = None,
          difficulty: str = "medium", warmth: float = 0.0,
          quality: str = "medium", daily_pool: bool = False) -> dict:
    title_ru = (qc.get("title_ru") or spec.category_ru)[:22]
    title_en = (qc.get("title_en") or spec.subject.title())[:22]
    tags = qc.get("tags") or []
    e = {
        "id": entry_id or spec.pid,
        # category is the English KEY (seasonal, nature, …) matching the id
        # prefix; the display names live in category_label.
        "category": spec.category,
        "category_label": {"ru": spec.category_ru, "en": spec.category_en},
        "title": {"ru": title_ru, "en": title_en},
        "tags": tags,
        "difficulty": difficulty,
        "price": 0,
        "source": config.CATALOG_SOURCE,
        "license": config.CATALOG_LICENSE,
        "flags": {"isNew": True, "isRare": False, "isPro": False},
        "files": {"full": full_rel, "thumb": thumb_rel},
        # Metadata DETECTED from the finished image by the QC model (style,
        # palette, time of day); for future app filters. Unknown keys are ignored.
        "style": qc.get("style") or spec.style["key"],
        "palette": qc.get("palette") or spec.palette["key"],
        "time_of_day": qc.get("time_of_day") or spec.time["key"],
        # Composition profile chosen by the creative director (recipe v3); extra
        # metadata for future app filters / batch-diversity review.
        "composition_profile": getattr(spec, "composition_profile", "") or "",
        # Recipe v3.1: the judge's recommended HIGHEST piece count for this
        # picture (48/96/150/280/500) + why. Metadata only — the app does not
        # read it yet.
        "max_pieces": qc.get("max_pieces", 150),
        "max_pieces_reason": qc.get("max_pieces_reason", ""),
        "quality": quality,
        "warmth": round(warmth, 3),
        "theme": spec.theme,
    }
    # availableFrom/To are intentionally NOT written any more: holiday pictures go
    # live immediately (the app no longer gates on an availability window).
    if daily_pool:
        e["daily_pool"] = True
    return e


def catalog_doc(entries: list[dict]) -> dict:
    return {
        "schema": SCHEMA,
        "base_url": BASE_URL,
        "count": len(entries),
        "items": entries,
    }


def merge_into(path: str, new_entries: list[dict]) -> dict:
    """Merge new entries into an existing published catalog (dedup by id)."""
    items: list[dict] = []
    seen: set[str] = set()
    try:
        with open(path, encoding="utf-8") as f:
            cur = json.load(f)
        for it in cur.get("items", []):
            items.append(it)
            seen.add(it["id"])
    except FileNotFoundError:
        pass
    for e in new_entries:
        if e["id"] not in seen:
            items.append(e)
            seen.add(e["id"])
    return catalog_doc(items)
