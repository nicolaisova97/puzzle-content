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
    "limbs, distorted faces, blurry, low detail, large empty areas, plain "
    # Criterion #1 (puzzle-ability): forbid the low-contrast / hazy looks that
    # make pieces indistinguishable.
    "background, fog, mist, haze, smoke, steam, atmospheric haze, depth haze, "
    "bloom, glow, lens flare, soft focus, heavy falling snow over the scene, "
    "whiteout, washed out, low contrast, monochrome, single flat colour field"
)
NEGATIVE_WARM_ONLY = "oversaturated yellow, sunset, golden hour"

# Appended to EVERY positive prompt: a picture must be interesting to ASSEMBLE.
PUZZLE_DIRECTIVE = (
    "Crisp sharp focus, clean well-defined outlines, strong local contrast. "
    "At least 3-4 clearly different colour zones (not monochrome). "
    "2-4 recognisable anchor objects the eye can latch onto. "
    "Distinct foreground, middle ground and background. "
    "Rich fine detail across the whole frame, many small distinguishable "
    "elements, no large empty or flat areas, no haze or blur."
)


@dataclass
class PromptSpec:
    pid: str
    theme: str
    category: str          # key, e.g. "seasonal"
    category_ru: str
    category_en: str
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
                # A permanent category: use its calendar subject seeds if it
                # defines any (keeps a forced category on-season, e.g. winter /
                # neutral flowers & food, never summer), else a generic subject.
                cat = cal["categories"][key]
                subs = cat.get("subjects") or [
                    f"a {key} scene rich in fine detail"]
                out.append((key, {"category": key, "subjects": subs}, None))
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


def _parse_viewpoints(raw):
    """Normalise the viewpoints list into (text, sea_only) tuples."""
    out = []
    for v in raw:
        if isinstance(v, dict):
            out.append((v["key"], bool(v.get("sea_only"))))
        else:
            out.append((v, False))
    return out


def build_batch(count: int, *, forced_themes=None, when=None, seed=0,
                ideas=None, forced_styles=None) -> list[PromptSpec]:
    cal = load_calendar()
    styles_doc = load_styles()
    cats = cal["categories"]
    when = when or dt.date.today()

    themes = active_themes(cal, when, forced_themes)
    if not themes:  # fall back to permanent categories
        themes = [(k, {"category": k, "subjects": [
            f"a {k} scene rich in fine detail"]}, None)
            for k in list(cats)[:3]]
    theme_by_key = {k: (t, avail) for k, t, avail in themes}

    styles = styles_doc["styles"]
    by_key = {s["key"]: s for s in styles}
    if forced_styles:
        # Pilot / forced run: use exactly these style keys (cycled), ignoring
        # weights — so e.g. two keys over six pictures give three each.
        missing = [k for k in forced_styles if k not in by_key]
        if missing:
            raise ValueError(f"unknown style keys: {missing}")
        style_pool = [by_key[k] for k in forced_styles]
    else:
        # Weighted style rotation: expand each style by its weight (photo ×2).
        style_pool = []
        for s in styles:
            style_pool += [s] * int(s.get("weight", 1))
    weighted_styles = style_pool
    palettes = styles_doc["palettes"]
    warm_palettes = [p for p in palettes if p["warm"]]
    cool_palettes = [p for p in palettes if not p["warm"]]
    times = styles_doc["times"]
    viewpoints = _parse_viewpoints(styles_doc["viewpoints"])

    # Build the ordered list of subject "sources": the creative director's chosen
    # ideas if given, else the calendar subjects.
    sources = []  # (subject, theme_key, suggested_viewpoint)
    if ideas:
        for idea in ideas[:count]:
            sources.append((idea.subject, idea.theme, idea.viewpoint))
    else:
        per = {}
        for i in range(count):
            tk, t, _ = themes[i % len(themes)]
            subs = t["subjects"]
            per[tk] = per.get(tk, 0)
            sources.append((subs[per[tk] % len(subs)], tk, None))
            per[tk] += 1

    max_warm = int(math.floor(count * config.MAX_WARM_FRACTION))
    existing_ids, tagsets = _existing_tag_index()
    used_ids: set[str] = set()

    specs: list[PromptSpec] = []
    warm_used = 0
    for i, (subject, theme_key, sug_view) in enumerate(sources):
        theme, avail = theme_by_key.get(theme_key, (themes[0][1], themes[0][2]))
        cat_key = theme.get("category", "seasonal")
        cat = cats.get(cat_key, {"ru": cat_key.capitalize()})

        # Viewpoint: honour a suggestion, else rotate. "underwater" only for sea.
        allowed = [v for v, sea in viewpoints if (cat_key == "sea" or not sea)]
        viewpoint = sug_view or allowed[(i + seed) % len(allowed)]
        if "underwater" in viewpoint.lower() and cat_key != "sea":
            viewpoint = allowed[(i + seed) % len(allowed)]
        if _too_similar(subject, tagsets):
            subject = f"{subject}, {viewpoint}"

        # Forced styles cycle deterministically (0,1,0,1,…) so N keys over the
        # batch give an even split; weighted rotation keeps the seed offset.
        s_idx = i if forced_styles else (i + seed)
        style = weighted_styles[s_idx % len(weighted_styles)]
        time = times[(i + seed // 2) % len(times)]
        # Palette: a style with own_palette carries its own palette + light and is
        # NEVER mixed with a rotation palette (and doesn't consume the warm slot).
        if style.get("own_palette"):
            palette = style["palette"]
        elif warm_used < max_warm and (i % 3 == 2):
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
            f"{PUZZLE_DIRECTIVE} Portrait 2:3 composition. Single scene."
        )

        # Short, catalogue-style id: {theme}_{1-2 keywords}_{NN}, <=32 chars
        # (e.g. winter_snowy_forest_01). Unique vs the existing catalogue + batch.
        kws = [w for w in slugify(subject).split("_")
               if len(w) > 3 and w not in _ID_STOPWORDS and w != theme_key][:2]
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
            category_en=cat.get("en", cat_key.capitalize()),
            subject=subject, style=style, palette=palette, time=time,
            viewpoint=viewpoint, positive=positive, negative=negative,
            available_from=af, available_to=at,
        ))
    return specs
