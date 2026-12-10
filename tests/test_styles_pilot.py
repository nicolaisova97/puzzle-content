"""Recipe v2: own_palette styles, the style pilot, and the IP/gore judge gate."""
import datetime as dt

from pipeline import prompts, quality_check as qc
from pipeline.prompts import build_pilot, load_styles, styles_by_key

PILOT_STYLES = ["cinematic_photo", "anime_scenic", "detailed_cartoon",
                "ukiyo_poster", "epic_fantasy_paint", "synthwave_retro",
                "popart_comic", "layered_vector"]


def test_styles_yaml_has_v2_styles_own_palette():
    byk = styles_by_key(load_styles())
    for k in PILOT_STYLES:
        assert k in byk, k
        assert byk[k].get("own_palette") is True, k
        assert byk[k].get("pilot_subject"), k
    # Retired soft styles are weight 0 (kept for back-classification).
    for k in ("painterly", "watercolor", "stained_glass"):
        assert byk[k]["weight"] == 0, k


def test_base_block_and_negative_in_every_prompt():
    specs = build_pilot(PILOT_STYLES, when=dt.date(2026, 12, 20))
    for s in specs:
        assert prompts.BASE_EN in s.positive
        assert "no existing copyrighted characters" in s.negative


def test_pilot_builds_one_per_style_unique_ids():
    specs = build_pilot(PILOT_STYLES, when=dt.date(2026, 12, 20))
    assert len(specs) == len(PILOT_STYLES)
    assert len({s.pid for s in specs}) == len(specs)
    for spec, key in zip(specs, PILOT_STYLES):
        assert spec.style["key"] == key
        # own_palette: no "Palette:" line injected, and no sunset ban appended.
        assert "Palette:" not in spec.positive
        assert "sunset" not in spec.negative
        # pilot theme is an existing category key (no new categories).
        assert spec.category in load_styles_categories()


def load_styles_categories():
    import yaml
    from pipeline import config
    with open(f"{config.THEME_DIR}/calendar.yaml", encoding="utf-8") as f:
        return set(yaml.safe_load(f)["categories"].keys())


def test_own_palette_in_weighted_batch_has_no_palette_line():
    specs = prompts.build_batch(8, forced_themes=["winter"],
                                when=dt.date(2026, 12, 20), seed=3)
    own = {s["key"] for s in load_styles()["styles"] if s.get("own_palette")}
    for s in specs:
        if s.style["key"] in own:
            assert "Palette:" not in s.positive
            assert s.palette["key"] == "own"


def _assessment(**flaws):
    base = {"anatomy": False, "text": False, "ip": False, "gore": False,
            "collage": False, "flat_zones": False}
    base.update(flaws)
    return {"flaws": base, "score": 9, "assemble_interest": 9,
            "season_mismatch": False}


def test_judge_rejects_ip_and_gore():
    assert qc.passed(_assessment()) is True
    assert qc.passed(_assessment(ip=True)) is False
    assert qc.passed(_assessment(gore=True)) is False
