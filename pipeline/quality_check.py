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

from . import config
from .utils import slugify

_SYSTEM = (
    "You rate images that will become JIGSAW PUZZLES shown in portrait 2:3. "
    "Puzzles need rich fine detail everywhere and NO large flat/solid areas. "
    "Return STRICT JSON only."
)


def _instruction(spec) -> str:
    return (
        "Assess this image and return JSON with keys: "
        "score (integer 1-10 overall suitability as a detailed puzzle), "
        "reasons (array of short strings), "
        "flaws: {anatomy: bool (bad hands/paws/faces), text: bool (any letters/"
        "watermark/logo), collage: bool (collage/frame/split), flat_zones: bool "
        "(large plain areas bad for a puzzle)}, "
        "style_match (0-10 vs requested style), theme_match (0-10 vs subject), "
        "title_ru (<=22 chars, no quotes), title_en (<=22 chars), "
        "tags (array of 5-8 lowercase english keywords), "
        # Detect these FROM THE IMAGE as it actually looks (not from the request):
        "style (one of: painterly, watercolor, photo, vintage_book, "
        "stained_glass, ukiyoe, folk), "
        "palette (one of: cold_blue, green, pastel, night, snow_white, warm), "
        "time_of_day (one of: morning, day, evening, night, fog, snow). "
        f"Requested subject (for context only): {spec.subject!r}."
    )


VALID_STYLE = {"painterly", "watercolor", "photo", "vintage_book",
               "stained_glass", "ukiyoe", "folk"}
VALID_PALETTE = {"cold_blue", "green", "pastel", "night", "snow_white", "warm"}
VALID_TIME = {"morning", "day", "evening", "night", "fog", "snow"}


def assess(image_bytes: bytes, spec, *, dry_run: bool = False) -> dict:
    if dry_run:
        return _stub(image_bytes, spec)
    try:
        from openai import OpenAI
        client = OpenAI()
        b64 = base64.b64encode(image_bytes).decode()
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
    flaws = {"anatomy": False, "text": False, "collage": False,
             "flat_zones": (seed % 7 == 0)}
    words = [w for w in slugify(spec.subject).split("_") if len(w) > 2][:6]
    return _normalise({
        "score": score,
        "reasons": ["dry-run stub assessment"],
        "flaws": flaws,
        "style_match": 8, "theme_match": 8,
        "title_ru": f"{spec.category_ru}"[:22],
        "title_en": " ".join(words[:3]).title()[:22] or "Puzzle",
        "tags": words or [spec.category],
    }, spec)


def _normalise(d: dict, spec) -> dict:
    flaws = d.get("flaws", {}) or {}
    return {
        "score": int(d.get("score", 0)),
        "reasons": list(d.get("reasons", []))[:6],
        "flaws": {
            "anatomy": bool(flaws.get("anatomy", False)),
            "text": bool(flaws.get("text", False)),
            "collage": bool(flaws.get("collage", False)),
            "flat_zones": bool(flaws.get("flat_zones", False)),
        },
        "style_match": int(d.get("style_match", 0)),
        "theme_match": int(d.get("theme_match", 0)),
        "title_ru": str(d.get("title_ru", ""))[:22].strip(),
        "title_en": str(d.get("title_en", ""))[:22].strip(),
        "tags": [str(t).lower() for t in d.get("tags", [])][:8],
        # Detected-from-image metadata (fall back to the plan if unrecognised).
        "style": _pick(d.get("style"), VALID_STYLE, spec.style["key"]),
        "palette": _pick(d.get("palette"), VALID_PALETTE, spec.palette["key"]),
        "time_of_day": _pick(d.get("time_of_day"), VALID_TIME, spec.time["key"]),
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
        "reasons": [f"QC model unavailable ({err[:80]}) — visual review only"],
        "flaws": {},
        "style_match": 0, "theme_match": 0,
        "title_ru": spec.category_ru[:22],
        "title_en": " ".join(words[:3]).title()[:22] or "Puzzle",
        "tags": words or [spec.category],
    }, spec)
    return out


def passed(assessment: dict) -> bool:
    """A hard flaw (text/collage/anatomy) always fails; else score vs threshold."""
    f = assessment["flaws"]
    if f["text"] or f["collage"] or f["anatomy"]:
        return False
    return assessment["score"] >= config.QC_THRESHOLD
