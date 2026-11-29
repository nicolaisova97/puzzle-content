"""Builds a DIVERSE batch of prompts: rotates styles/palettes/times/viewpoints,
caps warm palettes at MAX_WARM_FRACTION, forbids sunset/golden-hour by default,
and de-duplicates subjects against the existing catalogue.
"""
from __future__ import annotations

import datetime as dt
import json
import math
import os
import random
from dataclasses import dataclass, field

import yaml

from . import config
from .utils import slugify

_ID_STOPWORDS = {"with", "over", "under", "and", "the", "from", "into", "onto",
                 "fresh", "pale", "deep", "soft", "bright", "little", "scene"}

NEGATIVE_BASE = (
    "text, letters, words, numbers, caption, signature, watermark, logo, frame, "
    "border, collage, split screen, UI, deformed hands, extra fingers, extra "
    "limbs, distorted faces, blurry, low detail, large empty areas, plain background"
)
NEGATIVE_WARM_ONLY = "oversaturated yellow, sunset, golden hour"


@dataclass
class PromptSpec:
    pid: str
    theme: str
    category: str          # key, e.g. "seasonal"
    category_ru: str
    subject: str
    style: dict
    palette: dict
    time: dict
    viewpoint: str
    positive: str
    negative: str
    available_from: str | None = None
    available_to: str | None = None


def _load(path):
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_calendar():
    return _load(os.path.join(config.THEME_DIR, "calendar.yaml"))


def load_styles():
    return _load(os.path.join(config.STYLE_DIR, "styles.yaml"))


def _existing_tag_index():
    if not os.path.exists(config.EXISTING_CATALOG):
        return set(), set()
    data = json.load(open(config.EXISTING_CATALOG, encoding="utf-8"))
    ids = {it["id"] for it in data["items"]}
    tagsets = [frozenset(t.lower() for t in it.get("tags", []))
               for it in data["items"]]
    return ids, tagsets


def _too_similar(subject: str, tagsets) -> bool:
    """A subject duplicates the catalogue if its keywords heavily overlap an
    existing item's tags (Jaccard over shared words)."""
    words = {w for w in slugify(subject).split("_") if len(w) > 3}
    for ts in tagsets:
        if not ts:
            continue
        inter = len(words & ts)
        if inter >= 3 and inter / max(1, len(words | ts)) >= 0.5:
            return True
    return False


def _date_iso(year: int, mmdd: str) -> str:
    m, d = (int(x) for x in mmdd.split("-"))
    return dt.date(year, m, d).isoformat()


def active_themes(cal: dict, when: dt.date, forced: list[str] | None):
    """Themes to generate for: forced keys if given, else the season for the
    month plus any holiday whose window covers `when`."""
    out = []
    if forced:
        for key in forced:
            if key in cal.get("seasons", {}):
                out.append((key, cal["seasons"][key], None))
            elif key in cal.get("holidays", {}):
                h = cal["holidays"][key]
                out.append((key, h, h.get("available")))
            elif key in cal.get("categories", {}):
                # a plain permanent category with generic subjects
                out.append((key, {"category": key, "subjects": [
                    f"a {key} scene rich in fine detail"]}, None))
        return out
    # Seasonal for the month.
    for key, s in cal.get("seasons", {}).items():
        if when.month in s.get("months", []):
            out.append((key, s, None))
    # Holidays whose window covers today.
    for key, h in cal.get("holidays", {}).items():
        if _in_window(when, h["window"]):
            out.append((key, h, h.get("available")))
    return out


def _in_window(when: dt.date, window: dict) -> bool:
    f, t = window["from"], window["to"]
    md = (when.month, when.day)
    fm = tuple(int(x) for x in f.split("-"))
    tm = tuple(int(x) for x in t.split("-"))
    if fm <= tm:
        return fm <= md <= tm
    return md >= fm or md <= tm  # wraps the new year


def build_batch(count: int, *, forced_themes=None, when=None, seed=0) -> list[PromptSpec]:
    cal = load_calendar()
    styles_doc = load_styles()
    cats = cal["categories"]
    when = when or dt.date.today()
    rng = random.Random(seed)

    themes = active_themes(cal, when, forced_themes)
    if not themes:  # fall back to permanent categories
        themes = [(k, {"category": k, "subjects": [
            f"a {k} scene rich in fine detail"]}, None)
            for k in list(cats)[:3]]

    styles = styles_doc["styles"]
    palettes = styles_doc["palettes"]
    warm_palettes = [p for p in palettes if p["warm"]]
    cool_palettes = [p for p in palettes if not p["warm"]]
    times = styles_doc["times"]
    viewpoints = styles_doc["viewpoints"]

    max_warm = int(math.floor(count * config.MAX_WARM_FRACTION))
    existing_ids, tagsets = _existing_tag_index()
    used_ids: set[str] = set()

    specs: list[PromptSpec] = []
    warm_used = 0
    ti = 0
    for i in range(count):
        theme_key, theme, avail = themes[i % len(themes)]
        cat_key = theme.get("category", "seasonal")
        cat = cats.get(cat_key, {"ru": cat_key.capitalize()})
        subjects = theme["subjects"]
        subject = subjects[(i // len(themes)) % len(subjects)]
        # Nudge duplicates by appending a distinguishing viewpoint.
        viewpoint = viewpoints[(i + seed) % len(viewpoints)]
        if _too_similar(subject, tagsets):
            subject = f"{subject}, {viewpoint}"

        style = styles[(i + seed) % len(styles)]
        time = times[(i + seed // 2) % len(times)]
        # Palette rotation with warm cap.
        if warm_used < max_warm and (i % 3 == 2):
            palette = warm_palettes[warm_used % len(warm_palettes)]
            warm_used += 1
        else:
            palette = cool_palettes[(i + seed) % len(cool_palettes)]

        negative = NEGATIVE_BASE
        if not palette["warm"]:
            negative = f"{negative}, {NEGATIVE_WARM_ONLY}"

        positive = (
            f"{subject}, {viewpoint}. "
            f"Style: {style['prompt']}. "
            f"Palette: {palette['prompt']}. Lighting: {time['prompt']}. "
            "Rich fine detail across the whole frame, many small elements, no "
            "large empty areas. Portrait 2:3 composition. Single scene."
        )

        # Short, catalogue-style id: {theme}_{1-2 keywords}_{NN}, <=32 chars
        # (e.g. winter_snowy_forest_01). Unique vs the existing catalogue + batch.
        kws = [w for w in slugify(subject).split("_")
               if len(w) > 3 and w not in _ID_STOPWORDS][:2]
        prefix = f"{theme_key}_{'_'.join(kws)}".strip("_")[:26].strip("_")
        nn = 1
        pid = f"{prefix}_{nn:02d}"
        while pid in used_ids or pid in existing_ids:
            nn += 1
            pid = f"{prefix}_{nn:02d}"
        used_ids.add(pid)

        af = at = None
        if avail:
            af = _date_iso(when.year, avail["from"])
            at_year = when.year + (1 if avail["to"] < avail["from"] else 0)
            at = _date_iso(at_year, avail["to"])

        specs.append(PromptSpec(
            pid=pid, theme=theme_key, category=cat_key, category_ru=cat["ru"],
            subject=subject, style=style, palette=palette, time=time,
            viewpoint=viewpoint, positive=positive, negative=negative,
            available_from=af, available_to=at,
        ))
    return specs
