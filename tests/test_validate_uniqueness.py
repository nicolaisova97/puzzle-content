"""Id/file uniqueness checks, incl. uniqueness against the live catalogue."""
from pipeline.validate_catalog import validate, check_against_live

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


def _item(i):
    return {**GOOD, "id": i,
            "files": {"full": f"images/{i}.webp", "thumb": f"previews/{i}.webp"}}


def _doc(items):
    return {"schema": "snappuzzle.catalog/1", "count": len(items), "items": items}


def test_two_entries_sharing_one_image_rejected():
    dup = {**_item("a_01"), "files": GOOD["files"]}  # points at forest's files
    errs = validate(_doc([GOOD, dup]))
    assert any("share one image" in e for e in errs), errs


def test_superset_passes_against_live():
    live = _doc([_item("a_01")])
    new = _doc([_item("a_01"), _item("b_01")])  # only adds b_01
    assert check_against_live(new, live) == []


def test_reused_live_id_with_different_files_rejected():
    live = _doc([_item("a_01")])
    reused = {**_item("a_01"),
              "files": {"full": "images/OTHER.webp", "thumb": "previews/OTHER.webp"}}
    errs = check_against_live(_doc([reused]), live)
    assert any("reused a live id" in e for e in errs), errs


def test_dropped_live_id_rejected():
    live = _doc([_item("a_01"), _item("b_01")])
    new = _doc([_item("a_01")])  # b_01 vanished
    errs = check_against_live(new, live)
    assert any("missing from the new catalogue" in e for e in errs), errs
