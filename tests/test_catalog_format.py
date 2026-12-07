"""Format checks for the app-format catalogue. Run: `python -m pytest`."""
from pipeline.validate_catalog import validate

GOOD = {
    "id": "winter_snowy_forest_01",
    "category": "seasonal",
    "category_label": {"ru": "Сезонное", "en": "Seasonal"},
    "title": {"ru": "Снежный лес", "en": "Snowy Forest"},
    "tags": ["snow", "forest", "winter"],
    "difficulty": "medium",
    "price": 0,
    "source": "AI (OpenAI gpt-image-2.6-sunburst)",
    "license": "AI-generated (OpenAI)",
    "flags": {"isNew": True, "isRare": False, "isPro": False},
    "files": {"full": "images/winter_snowy_forest_01.webp",
              "thumb": "previews/winter_snowy_forest_01.webp"},
}


def _doc(items):
    return {"schema": "snappuzzle.catalog/1", "count": len(items), "items": items}


def test_good_entry_passes():
    assert validate(_doc([GOOD])) == []


def test_russian_category_rejected():
    assert validate(_doc([{**GOOD, "category": "Сезонное"}]))


def test_unknown_category_rejected():
    assert validate(_doc([{**GOOD, "category": "nope"}]))


def test_bad_difficulty_rejected():
    assert validate(_doc([{**GOOD, "difficulty": "insane"}]))


def test_long_title_rejected():
    assert validate(_doc([{**GOOD,
                           "title": {"ru": "Очень длинное название картинки тут",
                                     "en": "ok"}}]))


def test_bad_id_rejected():
    assert validate(_doc([{**GOOD, "id": "Winter Snowy Forest!"}]))


def test_count_mismatch_rejected():
    d = _doc([GOOD])
    d["count"] = 5
    assert validate(d)
