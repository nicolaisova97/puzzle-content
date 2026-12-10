"""AI quality + description check with a vision model (OpenAI by default).

Returns, per image: a 1-10 score with reasons, specific flaw flags (bad anatomy,
text/watermark, collage/frame, big flat zones), style/theme match, AND a short
ru/en title (<=22 chars) + tags for the catalogue. One call does assess + describe.

--dry-run uses a deterministic offline stub (no API, no key).
"""
from __future__ import annotations

import base64
import hashlib
import json

from . import config, puzzle_check
from .utils import slugify

_SYSTEM = (
    "You rate images that will become JIGSAW PUZZLES shown in portrait 2:3. "
    "Criterion #1 is whether the picture is INTERESTING and feasible to ASSEMBLE: "
    "detail must be spread across the WHOLE frame with NO large flat/solid/hazy "
    "areas where pieces would be indistinguishable. A magenta grid is drawn over "
    "the image only to help you judge per-cell piece distinctness — ignore the "
    "grid lines themselves as picture content. "
    "These ship on the App Store, so also watch for intellectual-property and "
    "rating problems: any readable text/letters/numbers, logos, watermarks or "
    "brand badges; any recognisable EXISTING copyrighted character, mascot or "
    "celebrity likeness; a real identifiable car marque/model (unbranded "
    "fictional vehicles are fine); and blood, gore or horror. Mythology (Anubis, "
    "dragons, kitsune, vikings, samurai, phoenixes) and original characters are "
    "fine. Return STRICT JSON only."
)

# Which season a theme implies; used to reject off-season scenes (e.g. a summer
# harbour in a winter batch). Themes not listed impose no season constraint.
THEME_SEASON = {
    "winter": "winter", "new_year": "winter", "christmas": "winter",
    "spring": "spring", "easter": "spring",
    "summer": "summer",
    "autumn": "autumn", "halloween": "autumn",
}

# Season-neutral categories that must still never read as a particular season.
# Flowers & Food are meant to be winter/neutral here — a summery scene (a sunny
# lavender field, a beach picnic) is rejected even though no single season is
# required. Maps theme -> set of seasons the SCENE must NOT depict.
THEME_FORBID_SEASONS = {
    "flowers": {"summer"},
    "food": {"summer"},
}


def _instruction(spec) -> str:
    expected = THEME_SEASON.get(spec.theme)
    forbidden = THEME_FORBID_SEASONS.get(spec.theme, set())
    if expected:
        season_line = (
            f"season (one of: winter, spring, summer, autumn, none — the season "
            f"the SCENE ACTUALLY DEPICTS; the batch theme is {spec.theme!r} which "
            f"expects '{expected}', so flag a mismatch honestly). ")
    elif forbidden:
        season_line = (
            f"season (one of: winter, spring, summer, autumn, none — the season "
            f"the SCENE ACTUALLY DEPICTS; the batch theme is {spec.theme!r} and "
            f"must read as winter or season-neutral, NEVER {'/'.join(sorted(forbidden))} "
            f"— report the depicted season honestly). ")
    else:
        season_line = (
            "season (one of: winter, spring, summer, autumn, none — the season "
            "actually depicted). ")
    return (
        "Assess this image and return JSON with keys: "
        "score (integer 1-10 overall suitability as a detailed puzzle), "
        "assemble_interest (integer 0-10: how interesting AND feasible to piece "
        "together as a jigsaw — high only if detail covers the whole frame and "
        "pieces would be distinguishable), "
        "indistinct_zones (array of short strings naming regions/grid cells where "
        "pieces would be nearly identical, e.g. 'top sky', 'bottom water'; empty "
        "if none), "
        "reasons (array of short strings), "
        "flaws: {anatomy: bool (bad hands/paws/faces), text: bool (any letters/"
        "words/numbers/watermark/logo/brand badge visible), ip: bool (a "
        "recognisable existing copyrighted character, mascot or celebrity "
        "likeness, OR a real identifiable car marque/model; fictional unbranded "
        "vehicles and public-domain mythology are NOT ip), gore: bool (blood, "
        "gore or horror), collage: bool (collage/frame/split), flat_zones: bool "
        "(large plain/flat/hazy areas bad for a puzzle)}, "
        "style_match (0-10 vs requested style), theme_match (0-10 vs subject), "
        "title_ru (<=22 chars, no quotes), title_en (<=22 chars), "
        "tags (array of 5-8 lowercase english keywords), "
        "max_pieces (one of 48, 96, 150, 280, 500 — the HIGHEST jigsaw piece "
        "count at which this picture is still enjoyable AND feasible to assemble, "
        "judged from how finely and evenly distinguishable detail is spread: a "
        "picture with large calm areas gets a low cap, one richly detailed edge "
        "to edge gets a high cap), "
        "max_pieces_reason (<=80 chars, why that cap), "
        # Detect these FROM THE IMAGE as it actually looks (not from the request):
        "style (one of: cinematic_photo, anime_scenic, detailed_cartoon, "
        "ukiyo_poster, epic_fantasy_paint, synthwave_retro, popart_comic, "
        "layered_vector, cyberpunk_neon, vintage_book, folk), "
        "palette (one of: cold_blue, green, pastel, night, snow_white, warm), "
        "time_of_day (one of: morning, day, evening, night, fog, snow), "
        + season_line +
        f"Requested subject (for context only): {spec.subject!r}."
    )


VALID_STYLE = {
    # Recipe v2 styles:
    "cinematic_photo", "anime_scenic", "detailed_cartoon", "ukiyo_poster",
    "epic_fantasy_paint", "synthwave_retro", "popart_comic", "layered_vector",
    "cyberpunk_neon", "vintage_book", "folk",
    # Legacy keys kept so older images still classify:
    "painterly", "watercolor", "photo", "stained_glass", "ukiyoe"}
VALID_PALETTE = {"cold_blue", "green", "pastel", "night", "snow_white", "warm"}
VALID_TIME = {"morning", "day", "evening", "night", "fog", "snow"}
VALID_SEASON = {"winter", "spring", "summer", "autumn", "none"}
# Recipe v3.1: the judge recommends the highest sensible piece count. Surfaced
# into the catalogue (field `max_pieces`); the app is NOT wired to it yet.
VALID_MAX_PIECES = (48, 96, 150, 280, 500)
DEFAULT_MAX_PIECES = 150


def _pick_pieces(value) -> int:
    try:
        v = int(value)
    except (TypeError, ValueError):
        return DEFAULT_MAX_PIECES
    return v if v in VALID_MAX_PIECES else DEFAULT_MAX_PIECES


def assess(image_bytes: bytes, spec, *, dry_run: bool = False) -> dict:
    if dry_run:
        return _stub(image_bytes, spec)
    try:
        from openai import OpenAI
        client = OpenAI()
        # Show the judge the image with the puzzle grid drawn on, so it can point
        # at cells whose pieces would be indistinguishable.
        graded = puzzle_check.grid_overlay(image_bytes)
        b64 = base64.b64encode(graded).decode()
        # Current models use the Responses API with input_image (base64 data URL).
        resp = client.responses.create(
            model=config.QC_MODEL,
            input=[{"role": "user", "content": [
                {"type": "input_text",
                 "text": _SYSTEM + "\n\n" + _instruction(spec)
                 + "\n\nReturn ONLY a single JSON object."},
                {"type": "input_image",
                 "image_url": f"data:image/png;base64,{b64}"},
            ]}],
            text={"format": {"type": "json_object"}},
        )
        data = json.loads(resp.output_text)
        out = _normalise(data, spec)
        usage = getattr(resp, "usage", None)
        out["qc_in"] = int(getattr(usage, "input_tokens", 0) or 0)
        out["qc_out"] = int(getattr(usage, "output_tokens", 0) or 0)
        return out
    except Exception as e:  # never let QC crash the (paid) run — soft-pass
        out = _soft_pass(spec, str(e))
        return out


def _stub(image_bytes: bytes, spec) -> dict:
    """Deterministic pseudo-assessment so --dry-run exercises pass/reject/regen."""
    seed = int(hashlib.sha256(image_bytes).hexdigest(), 16)
    score = 6 + (seed % 5)  # 6..10; some land below the default threshold of 7
    flaws = {"anatomy": False, "text": False, "ip": False, "gore": False,
             "collage": False, "flat_zones": (seed % 7 == 0)}
    words = [w for w in slugify(spec.subject).split("_") if len(w) > 2][:6]
    return _normalise({
        "score": score,
        "assemble_interest": 5 + (seed % 6),  # 5..10; some below the min
        "indistinct_zones": [],
        "reasons": ["dry-run stub assessment"],
        "flaws": flaws,
        "style_match": 8, "theme_match": 8,
        "title_ru": f"{spec.category_ru}"[:22],
        "title_en": " ".join(words[:3]).title()[:22] or "Puzzle",
        "tags": words or [spec.category],
        "max_pieces": VALID_MAX_PIECES[seed % len(VALID_MAX_PIECES)],
        "max_pieces_reason": "dry-run stub cap",
        "season": THEME_SEASON.get(spec.theme, "none"),
    }, spec)


def _normalise(d: dict, spec) -> dict:
    flaws = d.get("flaws", {}) or {}
    season = _pick(d.get("season"), VALID_SEASON, "none")
    expected = THEME_SEASON.get(spec.theme)
    forbidden = THEME_FORBID_SEASONS.get(spec.theme, set())
    # Off-season: the scene depicts a real season that contradicts the batch's
    # expected season, OR one the theme explicitly forbids (e.g. summer flowers).
    season_mismatch = bool(
        (expected and season not in ("none", expected))
        or season in forbidden)
    return {
        "score": int(d.get("score", 0)),
        "assemble_interest": int(d.get("assemble_interest",
                                       d.get("score", 0))),
        "indistinct_zones": [str(z) for z in d.get("indistinct_zones", [])][:8],
        "reasons": list(d.get("reasons", []))[:6],
        "flaws": {
            "anatomy": bool(flaws.get("anatomy", False)),
            "text": bool(flaws.get("text", False)),
            "ip": bool(flaws.get("ip", False)),
            "gore": bool(flaws.get("gore", False)),
            "collage": bool(flaws.get("collage", False)),
            "flat_zones": bool(flaws.get("flat_zones", False)),
        },
        "style_match": int(d.get("style_match", 0)),
        "theme_match": int(d.get("theme_match", 0)),
        "title_ru": str(d.get("title_ru", ""))[:22].strip(),
        "title_en": str(d.get("title_en", ""))[:22].strip(),
        "tags": [str(t).lower() for t in d.get("tags", [])][:8],
        "max_pieces": _pick_pieces(d.get("max_pieces")),
        "max_pieces_reason": str(d.get("max_pieces_reason", ""))[:80].strip(),
        # Detected-from-image metadata (fall back to the plan if unrecognised).
        "style": _pick(d.get("style"), VALID_STYLE, spec.style["key"]),
        "palette": _pick(d.get("palette"), VALID_PALETTE, spec.palette["key"]),
        "time_of_day": _pick(d.get("time_of_day"), VALID_TIME, spec.time["key"]),
        "season": season,
        "season_expected": expected,
        "season_mismatch": season_mismatch,
        "qc_in": 0, "qc_out": 0,
    }


def _pick(value, valid: set, fallback: str) -> str:
    v = str(value or "").strip().lower()
    return v if v in valid else fallback


def _soft_pass(spec, err: str) -> dict:
    """QC model unavailable: keep the image (visual review only), don't crash."""
    words = [w for w in slugify(spec.subject).split("_") if len(w) > 2][:6]
    out = _normalise({
        "score": int(config.QC_THRESHOLD),
        "assemble_interest": int(config.PUZZLE_MIN_ASSEMBLE_INTEREST),
        "reasons": [f"QC model unavailable ({err[:80]}) — visual review only"],
        "flaws": {},
        "style_match": 0, "theme_match": 0,
        "title_ru": spec.category_ru[:22],
        "title_en": " ".join(words[:3]).title()[:22] or "Puzzle",
        "tags": words or [spec.category],
        "season": THEME_SEASON.get(spec.theme, "none"),
    }, spec)
    return out


def passed(assessment: dict) -> bool:
    """Reject on a hard flaw (text/logo, IP/known character or real car marque,
    gore, collage, anatomy, big flat zones), an off-season scene, a low
    assemble-interest, or a score below threshold."""
    f = assessment["flaws"]
    if (f["text"] or f["collage"] or f["anatomy"] or f["flat_zones"]
            or f.get("ip") or f.get("gore")):
        return False
    if assessment.get("season_mismatch"):
        return False
    if assessment.get("assemble_interest", 10) < config.PUZZLE_MIN_ASSEMBLE_INTEREST:
        return False
    return assessment["score"] >= config.QC_THRESHOLD
