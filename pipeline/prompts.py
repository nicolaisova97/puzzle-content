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

# Recipe v2 negative — appended to EVERY prompt (verbatim), then the extra
# puzzle-killers the pipeline has always forbidden (haze/blur/flat looks that
# make pieces indistinguishable). Bans text/logos/badges, existing copyrighted
# characters and celebrity likeness, blood/gore/horror, and dark vignettes.
NEGATIVE_BASE = (
    "no text, no letters, no words, no logos, no brand names, no badges, no "
    "license plate characters, no watermark, no signature, no existing "
    "copyrighted characters, no celebrity likeness, no blood, no gore, no "
    "horror, no fog, no haze, no mist, no blur, no bokeh, no depth-of-field "
    "blur, no large empty areas, no plain background, no vignette darkness, "
    # Extra puzzle-ability guards (keep pieces distinguishable):
    "numbers, caption, frame, border, collage, split screen, UI, deformed "
    "hands, extra fingers, extra limbs, distorted faces, smoke, steam, bloom, "
    "glow, lens flare, soft focus, heavy falling snow over the scene, whiteout, "
    "washed out, low contrast, monochrome, single flat colour field"
)
NEGATIVE_WARM_ONLY = "oversaturated yellow, sunset, golden hour"

# Recipe v2 base block — prepended (verbatim) to EVERY positive prompt.
BASE_EN = (
    "vertical 2:3 composition, one strong focal subject with a clear silhouette, "
    "placed in the lower or middle third, layered depth: detailed foreground "
    "framing element, rich midground, detailed background landmark; every area "
    "of the frame contains distinct shapes, textures and color variation; crisp "
    "sharp edges everywhere, deep focus, high micro-detail, dramatic directional "
    "light, saturated limited palette of 2–3 dominant colors plus one accent "
    "color, cinematic, wallpaper-quality, eye-catching."
)

# Appended to EVERY positive prompt: a picture must be interesting to ASSEMBLE.
PUZZLE_DIRECTIVE = (
    "Crisp sharp focus, clean well-defined outlines, strong local contrast. "
    "At least 3-4 clearly different colour zones (not monochrome). "
    "2-4 recognisable anchor objects the eye can latch onto. "
    "Distinct foreground, middle ground and background. "
    "Rich fine detail across the whole frame, many small distinguishable "
    "elements, no large empty or flat areas, no haze or blur. Sky, if any, is "
    "never empty (clouds, rays, birds, petals, stars) and is at most ~30% of the "
    "frame; dark zones are at most ~25% of the frame."
)

# Sentinel palette for own_palette styles: the style carries its own colour
# world, so no palette is rotated in and the warm-only negative is not added.
OWN_PALETTE = {"key": "own", "own": True, "warm": False, "prompt": None}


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


def styles_by_key(styles_doc: dict) -> dict:
    return {s["key"]: s for s in styles_doc["styles"]}


def _negative_for(palette: dict) -> str:
    """Base negative, plus the sunset/golden-hour ban unless the palette is warm
    or the style owns its palette (own_palette styles manage their own warmth)."""
    neg = NEGATIVE_BASE
    if not palette.get("own") and not palette.get("warm"):
        neg = f"{neg}, {NEGATIVE_WARM_ONLY}"
    return neg


def _assemble_positive(subject: str, viewpoint: str, style: dict,
                       palette: dict, time: dict) -> str:
    """Build the full positive prompt. The recipe base block + puzzle directive go
    into every prompt; the palette line is dropped for own_palette styles."""
    palette_line = ""
    if palette.get("prompt"):
        palette_line = f"Palette: {palette['prompt']}. "
    return (
        f"{subject}, {viewpoint}. "
        f"Style: {style['prompt']}. "
        f"{palette_line}Lighting: {time['prompt']}. "
        f"{BASE_EN} {PUZZLE_DIRECTIVE} Single scene, one picture, no collage."
    )


def _existing_tag_index():
    if not os.path.exists(config.EXISTING_CATALOG):
        return set(), set()
    data = json.load(open(config.EXISTING_CATALOG, encoding="utf-8"))
    ids = {it["id"] for it in data["items"]}
    tagsets = [frozenset(t.lower() for t in it.get("tags", []))
               for it in data["items"]]
    return ids, tagsets


def published_ids() -> set[str]:
    """Ids already LIVE in the published catalogue (site/catalog.json). A new
    batch must never reuse one of these — reusing an id makes merge_into drop the
    new entry while its image silently overwrites the published file. Fed into the
    id-uniqueness guard in build_batch so a fresh picture always gets a new id."""
    path = os.path.join(config.SITE_DIR, "catalog.json")
    try:
        data = json.load(open(path, encoding="utf-8"))
        return {it["id"] for it in data.get("items", [])}
    except (FileNotFoundError, ValueError, KeyError):
        return set()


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
                ideas=None) -> list[PromptSpec]:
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
    # Weighted style rotation: expand each style by its weight (photo ×2).
    weighted_styles = []
    for s in styles:
        weighted_styles += [s] * int(s.get("weight", 1))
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
    # Also avoid ids already LIVE in the published catalogue, so a fresh picture
    # never collides with (and silently overwrites) a published one.
    existing_ids = existing_ids | published_ids()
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

        style = weighted_styles[(i + seed) % len(weighted_styles)]
        time = times[(i + seed // 2) % len(times)]
        # Palette: own_palette styles carry their own colour world (no rotation,
        # not counted toward the warm cap). Others rotate with the warm cap.
        if style.get("own_palette"):
            palette = OWN_PALETTE
        elif warm_used < max_warm and (i % 3 == 2):
            palette = warm_palettes[warm_used % len(warm_palettes)]
            warm_used += 1
        else:
            palette = cool_palettes[(i + seed) % len(cool_palettes)]

        negative = _negative_for(palette)
        positive = _assemble_positive(subject, viewpoint, style, palette, time)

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


def build_pilot(style_keys: list[str], *, when=None, seed: int = 0
                ) -> list[PromptSpec]:
    """One picture per style, for a style showcase pilot. Each style supplies its
    own winter / season-neutral `pilot_subject` + `pilot_theme` (an existing app
    category key), so the pilot never trips the season judge and no new category
    is introduced. own_palette styles use their embedded palette; the palette
    rotation and warm cap do not apply."""
    cal = load_calendar()
    styles = styles_by_key(load_styles())
    cats = cal["categories"]
    when = when or dt.date.today()
    times = load_styles()["times"]
    viewpoints = _parse_viewpoints(load_styles()["viewpoints"])
    land_views = [v for v, sea in viewpoints if not sea]

    existing_ids, _ = _existing_tag_index()
    existing_ids = existing_ids | published_ids()
    used_ids: set[str] = set()

    specs: list[PromptSpec] = []
    for i, key in enumerate(style_keys):
        style = styles.get(key)
        if style is None:
            raise KeyError(f"unknown style key for pilot: {key!r}")
        subject = (style.get("pilot_subject")
                   or f"a {key} scene rich in fine detail").strip()
        cat_key = style.get("pilot_theme", "seasonal")
        cat = cats.get(cat_key, {"ru": cat_key.capitalize()})
        viewpoint = land_views[(i + seed) % len(land_views)]
        time = times[(i + seed) % len(times)]
        palette = OWN_PALETTE

        negative = _negative_for(palette)
        positive = _assemble_positive(subject, viewpoint, style, palette, time)

        kws = [w for w in slugify(subject).split("_")
               if len(w) > 3 and w not in _ID_STOPWORDS and w != cat_key][:2]
        prefix = f"{cat_key}_{'_'.join(kws)}".strip("_")[:26].strip("_")
        nn = 1
        pid = f"{prefix}_{nn:02d}"
        while pid in used_ids or pid in existing_ids:
            nn += 1
            pid = f"{prefix}_{nn:02d}"
        used_ids.add(pid)

        specs.append(PromptSpec(
            pid=pid, theme=cat_key, category=cat_key, category_ru=cat["ru"],
            category_en=cat.get("en", cat_key.capitalize()),
            subject=subject, style=style, palette=palette, time=time,
            viewpoint=viewpoint, positive=positive, negative=negative,
        ))
    return specs
