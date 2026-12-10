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

# Recipe v3 negative — appended to EVERY prompt. Keeps the v2 bans on
# text/logos/IP/characters/anatomy and the puzzle-killers, and ADDS bans on the
# composition clichés v2 over-encouraged (corner framing, auto birds/petals,
# default sun/moon discs, repeated lanterns, decorative clutter). It forbids the
# REPETITION of those motifs, never the motifs themselves (a scene may still use
# a branch or a sun when it genuinely calls for one).
NEGATIVE_BASE = (
    "no text, no letters, no words, no numbers, no typography, no logos, no "
    "trademarks, no brand names, no badges, no license plate characters, no "
    "watermark, no signature, "
    "no existing copyrighted characters, no recognizable fictional characters "
    "from existing franchises, no celebrity likeness, "
    "no recognizable real-world vehicle makes or models, no designs resembling "
    "identifiable production vehicles, "
    "no repetitive composition templates, no mandatory corner framing, no "
    "decorative branches in every corner, no automatically added birds, petals "
    "or floating particles, no unnecessary sun or moon discs, no repeated "
    "lantern decorations, no excessive decorative clutter, no repetitive "
    "background patterns, no generic fantasy wallpaper composition, "
    "no blood, no gore, no horror, no fog, no haze, no mist, no blur, no bokeh, "
    "no collage, no split screen, no UI, no frames, no borders, no captions, "
    "no distorted anatomy, no extra limbs or fingers, no large featureless "
    "regions, no washed out low-contrast areas, "
    "no large empty dark sky, no blank open water, no smooth featureless "
    "reflections, no large expanse of uniform ice or snow, "
    "no mirror symmetry, no duplicated identical left and right halves"
)
NEGATIVE_WARM_ONLY = "oversaturated yellow"

# Recipe v3 base block — prepended to EVERY positive prompt. Neutral on
# composition on purpose: it asks for a rich, intentional image but lets the
# SUBJECT (and the composition profile) decide the layout — no fixed focal
# placement, framing element or background landmark.
BASE_EN = (
    "Vertical 2:3 composition. Create a visually rich, carefully composed "
    "illustration with a distinctive visual identity. Choose the focal "
    "arrangement, perspective, spatial layout and distribution of detail "
    "according to the subject. Use a combination of large recognizable forms, "
    "medium-sized structural elements and numerous small distinguishable "
    "details. Maintain clear visual separation between important objects. Use "
    "varied textures, materials, surface patterns and environmental details "
    "throughout the image. Create natural depth through perspective, scale, "
    "overlapping shapes, lighting and spatial relationships where appropriate. "
    "Use a deliberate color palette suited to the scene. Preserve strong local "
    "contrast and clearly distinguishable visual elements. The composition must "
    "feel intentional and unique, not generated from a reusable decorative "
    "template."
)

# Appended to EVERY positive prompt: a picture must be interesting to ASSEMBLE —
# through VARIED visual information, not maximum object density. Calm regions are
# allowed if they still carry texture/tone/structure.
PUZZLE_DIRECTIVE = (
    "JIGSAW PUZZLE REQUIREMENTS: The image must remain highly detailed and "
    "enjoyable to assemble. Maintain visual information across the entire "
    "canvas, but vary the density and scale of detail naturally. Use large "
    "recognizable shapes, medium-sized objects and structures, small intricate "
    "details, distinct surface textures, varied color transitions, recognizable "
    "material differences and irregular but coherent patterns. Avoid large "
    "featureless regions and repetitive visual patterns. Do not fill every "
    "available space with decorative objects; some regions may be visually "
    "calmer, provided they contain enough texture, tonal variation or "
    "recognizable structure. Adjacent regions should contain distinguishable "
    "shapes, textures or color relationships. Avoid repeating the same small "
    "decorative elements throughout the composition. "
    "Avoid large visually uniform areas in particular: a plain dark sky, open "
    "water, smooth reflective surfaces, blank snowfields or large expanses of "
    "repeating ice. If such a region is unavoidable it must still carry "
    "distinguishable shapes, surface texture and varied light so the pieces "
    "there differ from one another. Do not build the image around mirror "
    "symmetry: the left and right halves must contain different details rather "
    "than one being a reflection of the other."
)

# Appended ONLY to vehicle subjects (recipe v3 §6): force a fully original
# silhouette so the IP judge does not flag a real make/model.
VEHICLE_DIRECTIVE = (
    "All vehicles must have completely original fictional designs. Invent a "
    "unique vehicle silhouette that does not resemble any recognizable "
    "production vehicle, manufacturer or model. Avoid recognizable combinations "
    "of headlights, body proportions, grilles, windows, rear lights and "
    "aerodynamic features. Do not reference real vehicle manufacturers, model "
    "names, specific production eras or recognizable automotive design language. "
    "Create original fictional industrial design. No logos, emblems, badges or "
    "readable license plates."
)
_VEHICLE_WORDS = ("car", "cars", "coupe", "vehicle", "automobile", "truck",
                  "motorcycle", "motorbike", "scooter", "van", "bus", "roadster",
                  "sedan", "supercar", "sportscar", "racecar", "racer",
                  # transport category (recipe v3.1++): trains, ships, air craft —
                  # all fictional too, no real-model silhouettes or liveries.
                  "train", "locomotive", "railcar", "tram", "monorail",
                  "ship", "boat", "vessel", "steamer", "ferry", "yacht", "liner",
                  "submarine", "airship", "dirigible", "zeppelin", "blimp",
                  "balloon", "airplane", "aeroplane", "aircraft", "plane")

# Seasonal adaptation (recipe v3 §3): a season is an ENVIRONMENT, not a fixed
# decoration set. Winter does not automatically mean snow + lanterns + berries.
SEASONAL_ADAPTATION = (
    "Seasonal adaptation: represent the requested season through appropriate "
    "environmental details, materials, vegetation, weather and lighting. Winter "
    "does not automatically mean snow-covered trees, falling snow, festive "
    "lanterns, red berries, frozen lakes or holiday decorations. Possible winter "
    "environments include dry frozen landscapes, snowy forests, frost-covered "
    "architecture, icy coastlines, winter cities, indoor winter scenes, mountain "
    "villages and clear cold landscapes. Choose only the seasonal elements that "
    "naturally belong to the requested scene; do not repeat the same seasonal "
    "decoration across images. "
    "When the requested season is winter, keep genuine cold-season cues such as "
    "frost, ice, cold directional light, bare or snow-dusted branches and warm "
    "winter clothing, and do NOT use golden autumn foliage, red or orange maple "
    "leaves or warm autumn colour schemes; snow itself remains optional."
)

# 10 composition profiles (recipe v3 §7). The creative director assigns one per
# idea by subject; build_batch injects its fragment. A batch should not lean on
# any single profile (enforced in creative_director.select_diverse).
COMPOSITION_PROFILES = {
    "panoramic": "a wide panoramic composition with multiple receding planes and "
                 "a broad horizontal sweep of the landscape",
    "architectural": "an architecture-led composition built from facades, "
                     "structures and interior spaces with strong perspective lines",
    "symmetrical": "a deliberately symmetrical, frontal composition balanced "
                   "around a central axis",
    "diagonal": "a dynamic diagonal composition with strong leading lines and a "
                "sense of movement across the frame",
    "top_down": "a top-down overhead composition looking straight down on the "
                "scene and its objects",
    "close_up": "a close-up composition that fills the frame with one large "
                "subject and its intricate surface detail",
    "isometric": "an isometric constructed-world composition, objects arranged on "
                 "a tilted grid, often as a cut-away",
    "environmental": "an immersive environmental composition where the setting "
                     "fills most of the frame, with little or no open sky",
    "character_scene": "a character-centred composition with an original figure "
                       "amid a detailed scene of action",
    "object_collection": "a composition of many separate, individually "
                         "recognizable objects arranged across the frame (not "
                         "necessarily an interior)",
}
COMPOSITION_KEYS = list(COMPOSITION_PROFILES)


def is_vehicle_subject(text: str) -> bool:
    words = set(text.lower().replace("/", " ").replace(",", " ")
                .replace("-", " ").split())
    return any(w in words or (w + "s") in words for w in _VEHICLE_WORDS)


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
    composition_profile: str = ""
    lighting: str = ""
    weather: str = ""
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


def _assemble_positive(subject: str, viewpoint: str, style: dict, palette: dict,
                       *, composition: str = "", lighting: str = "") -> str:
    """Build the full positive prompt. The recipe v3 base block + puzzle directive
    go into every prompt; the palette line is dropped for own_palette styles; a
    composition-profile line and a vehicle directive are added when present."""
    palette_line = f"Palette: {palette['prompt']}. " if palette.get("prompt") else ""
    comp_line = f"Composition: {composition}. " if composition else ""
    light_line = f"Lighting: {lighting}. " if lighting else ""
    vehicle_line = f" {VEHICLE_DIRECTIVE}" if is_vehicle_subject(subject) else ""
    return (
        f"{subject}, {viewpoint}. "
        f"Style: {style['prompt']}. "
        f"{palette_line}{comp_line}{light_line}"
        f"{BASE_EN} {PUZZLE_DIRECTIVE}{vehicle_line} "
        f"Single scene, one picture, no collage."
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
            elif key in cal.get("pools", {}):
                p = cal["pools"][key]
                out.append((key, {"category": p["category"],
                                  "subjects": p.get("subjects", [])}, None))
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
    # Year-round pools (recipe v3.1): always available to the director alongside
    # the season, so a batch is ~1/3 seasonal + ~2/3 year-round (the proportion
    # itself is enforced in creative_director.select_diverse).
    for key, p in cal.get("pools", {}).items():
        out.append((key, {"category": p["category"],
                          "subjects": p.get("subjects", [])}, None))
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
    style_map = {s["key"]: s for s in styles}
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
    # ideas (carrying composition profile, viewpoint, lighting) if given, else the
    # calendar subjects with a rotated profile/viewpoint.
    sources = []  # dicts: subject, theme, viewpoint, composition_profile, lighting, weather
    if ideas:
        for idea in ideas[:count]:
            sources.append({
                "subject": idea.subject, "theme": idea.theme,
                "viewpoint": idea.viewpoint,
                "composition_profile": getattr(idea, "composition_profile", "") or "",
                "lighting": getattr(idea, "lighting", "") or "",
                "weather": getattr(idea, "weather", "") or "",
                # Optional per-subject STYLE pin (recipe v3.1++): lets a curated
                # subject fix its render style (e.g. an `art` old-master pastiche)
                # instead of taking the rotated one. Blank = rotate as usual.
                "style": getattr(idea, "style_key", "") or "",
            })
    else:
        per = {}
        for i in range(count):
            tk, t, _ = themes[i % len(themes)]
            subs = t["subjects"]
            per[tk] = per.get(tk, 0)
            sources.append({
                "subject": subs[per[tk] % len(subs)], "theme": tk,
                "viewpoint": None,
                "composition_profile": COMPOSITION_KEYS[(i + seed) % len(COMPOSITION_KEYS)],
                "lighting": "", "weather": "",
            })
            per[tk] += 1

    max_warm = int(math.floor(count * config.MAX_WARM_FRACTION))
    existing_ids, tagsets = _existing_tag_index()
    # Also avoid ids already LIVE in the published catalogue, so a fresh picture
    # never collides with (and silently overwrites) a published one.
    existing_ids = existing_ids | published_ids()
    used_ids: set[str] = set()

    specs: list[PromptSpec] = []
    warm_used = 0
    for i, src in enumerate(sources):
        subject, theme_key = src["subject"], src["theme"]
        if theme_key in theme_by_key:
            theme, avail = theme_by_key[theme_key]
        elif theme_key in cats:
            # A curated subject may name a plain category key (cozy, food, sea…)
            # that has no year-round pool; resolve it straight to that category.
            theme, avail = {"category": theme_key}, None
        else:
            theme, avail = themes[0][1], themes[0][2]
        cat_key = theme.get("category", "seasonal")
        cat = cats.get(cat_key, {"ru": cat_key.capitalize()})

        # Viewpoint: honour the director's choice, else rotate. "underwater" only
        # for sea.
        allowed = [v for v, sea in viewpoints if (cat_key == "sea" or not sea)]
        viewpoint = src.get("viewpoint") or allowed[(i + seed) % len(allowed)]
        if "underwater" in viewpoint.lower() and cat_key != "sea":
            viewpoint = allowed[(i + seed) % len(allowed)]
        if _too_similar(subject, tagsets):
            subject = f"{subject}, {viewpoint}"

        # Composition profile: validate the director's choice, else rotate.
        profile = src.get("composition_profile")
        if profile not in COMPOSITION_PROFILES:
            profile = COMPOSITION_KEYS[(i + seed) % len(COMPOSITION_KEYS)]
        comp_prompt = COMPOSITION_PROFILES[profile]

        style = style_map.get(src.get("style")) or \
            weighted_styles[(i + seed) % len(weighted_styles)]
        time = times[(i + seed // 2) % len(times)]
        # Lighting: the director may specify it directly; else use the rotated
        # time-of-day prompt (decoupled from the season/environment).
        lighting = src.get("lighting") or time["prompt"]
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
        positive = _assemble_positive(subject, viewpoint, style, palette,
                                      composition=comp_prompt, lighting=lighting)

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
            composition_profile=profile, lighting=lighting,
            weather=src.get("weather", ""),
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
        profile = COMPOSITION_KEYS[(i + seed) % len(COMPOSITION_KEYS)]

        negative = _negative_for(palette)
        positive = _assemble_positive(subject, viewpoint, style, palette,
                                      composition=COMPOSITION_PROFILES[profile],
                                      lighting=time["prompt"])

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
            composition_profile=profile, lighting=time["prompt"],
        ))
    return specs
