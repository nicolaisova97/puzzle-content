"""Recipe v3.1: world/palette batch caps, winter!=autumn cues, the judge's
max_pieces recommendation, the fine (12x16) twin metric, and the uniform-zone /
mirror-symmetry prompt guidance."""
import io

from PIL import Image

from pipeline import prompts, puzzle_check, quality_check
from pipeline.creative_director import Idea, select_diverse


def _idea(subject, *, world="nature", family="earthy", colors=None,
          profile="panoramic", score=8, weather="clear", category="nature",
          theme="nature"):
    return Idea(subject=subject, theme=theme, category=category,
                viewpoint="wide", wow=score, puzzle=score, note="",
                composition_profile=profile, lighting="daylight", weather=weather,
                dominant_colors=colors or ["grey", "white"],
                palette_family=family, world=world)


def _spec(theme="nature"):
    class _S:
        style = {"key": "folk"}; palette = {"key": "snow_white"}
        time = {"key": "day"}; composition_profile = "panoramic"
    s = _S()
    s.theme = theme
    return s


def _png(color=(120, 90, 60)):
    buf = io.BytesIO()
    Image.new("RGB", (64, 96), color).save(buf, format="PNG")
    return buf.getvalue()


# --- item 1: prompt guidance -------------------------------------------------
def test_uniform_zone_and_symmetry_guidance_in_prompts():
    assert "uniform" in prompts.PUZZLE_DIRECTIVE.lower()
    assert "mirror symmetry" in prompts.PUZZLE_DIRECTIVE.lower()
    assert "mirror symmetry" in prompts.NEGATIVE_BASE.lower()
    # and they reach the assembled positive prompt
    pos = prompts._assemble_positive("a scene", "wide", {"prompt": "x"},
                                     prompts.OWN_PALETTE, composition="c",
                                     lighting="l")
    assert "left and right halves" in pos.lower()


# --- item 3: winter != autumn ------------------------------------------------
def test_winter_not_autumn_cue():
    s = prompts.SEASONAL_ADAPTATION.lower()
    assert "autumn" in s and "maple" in s
    assert "snow itself remains optional" in s


# --- item 2: world + palette caps -------------------------------------------
def test_world_caps_architecture_and_water():
    ideas = [_idea(f"a grand palace tower {i}", world="architecture",
                   profile=prompts.COMPOSITION_KEYS[i % 10], score=10)
             for i in range(5)]
    ideas += [_idea(f"a wide river harbour {i}", world="water",
                    profile=prompts.COMPOSITION_KEYS[i % 10], score=9)
              for i in range(5)]
    ideas += [_idea(f"a quiet pine meadow {i}", world="nature",
                    profile=prompts.COMPOSITION_KEYS[i % 10], score=4)
              for i in range(8)]
    select_diverse(ideas, 8, winter=False)
    chosen = [i for i in ideas if i.chosen]
    assert len(chosen) == 8
    assert sum(i.is_architecture for i in chosen) <= 3
    assert sum(i.is_water for i in chosen) <= 2


def test_blue_amber_and_red_caps():
    ideas = [_idea(f"a blue hall with amber lamps {i}", family="blue and amber",
                   colors=["blue", "amber"], profile=prompts.COMPOSITION_KEYS[i % 10],
                   score=10) for i in range(6)]
    ideas += [_idea(f"a red and black banner hall {i}", family="red and black",
                    colors=["red", "black"], profile=prompts.COMPOSITION_KEYS[i % 10],
                    score=9) for i in range(6)]
    ideas += [_idea(f"a green mossy grove {i}", family="green monochrome",
                    colors=["green", "moss"], profile=prompts.COMPOSITION_KEYS[i % 10],
                    score=4) for i in range(6)]
    select_diverse(ideas, 8, winter=False)
    chosen = [i for i in ideas if i.chosen]
    assert len(chosen) == 8
    assert sum(i.is_blue_amber for i in chosen) <= 2
    assert sum(i.has_red_accent for i in chosen) < 8   # not in every picture


def test_seasonal_mix_about_one_third():
    # 8 seasonal + 12 year-round ideas; batch of 12 should keep seasonal ~1/3.
    ideas = [_idea(f"snowy seasonal {i}", category="seasonal",
                   profile=prompts.COMPOSITION_KEYS[i % 10], score=10)
             for i in range(8)]
    ideas += [_idea(f"year-round world {i}", category="nature", world="nature",
                    profile=prompts.COMPOSITION_KEYS[i % 10], score=9)
              for i in range(12)]
    ideas.sort(key=lambda x: x.score, reverse=True)
    select_diverse(ideas, 12, winter=True)
    chosen = [i for i in ideas if i.chosen]
    assert len(chosen) == 12
    seasonal = sum(1 for i in chosen if i.is_seasonal)
    assert seasonal <= 5          # ~1/3 of 12 (round(12/3)=4, small slack)


def test_overused_motifs_capped_to_one():
    ideas = [_idea(f"a frosty scene with red berries {i}", category="nature",
                   profile=prompts.COMPOSITION_KEYS[i % 10], score=10)
             for i in range(6)]
    ideas += [_idea(f"a hidden cat by the hearth {i}", category="cozy",
                    profile=prompts.COMPOSITION_KEYS[i % 10], score=9)
              for i in range(6)]
    ideas += [_idea(f"a plain workshop {i}", category="cozy", world="objects",
                    profile=prompts.COMPOSITION_KEYS[i % 10], score=4)
              for i in range(8)]
    ideas.sort(key=lambda x: x.score, reverse=True)
    select_diverse(ideas, 8, winter=False)
    chosen = [i for i in ideas if i.chosen]
    assert len(chosen) == 8
    assert sum(1 for i in chosen if "berries" in i.overused_keys) <= 1
    assert sum(1 for i in chosen if "cat" in i.overused_keys) <= 1


# --- item 3: new themes + S9 style -------------------------------------------
def test_year_round_pools_in_active_themes():
    import datetime as dt
    cal = prompts.load_calendar()
    keys = [k for k, _, _ in prompts.active_themes(cal, dt.date(2026, 12, 10), None)]
    for pool in ("japan", "cars", "wild_nature", "wildlife", "cyberpunk",
                 "workshops", "myths"):
        assert pool in keys, (pool, keys)
    # forced resolution of a pool key works too
    forced = prompts.active_themes(cal, dt.date(2026, 7, 1), ["cyberpunk"])
    assert forced and forced[0][0] == "cyberpunk"
    assert forced[0][1]["category"] == "future"   # cyberpunk -> Future category


def test_new_category_keys_are_valid():
    """The new category keys carry display labels and validate in the catalogue."""
    from pipeline import validate_catalog
    cats = validate_catalog.valid_categories()
    for k in ("japan", "cars", "future", "myths", "workshops"):
        assert k in cats, (k, sorted(cats))
    # pools route to the intended categories
    cal = prompts.load_calendar()
    want = {"japan": "japan", "cars": "cars", "cyberpunk": "future",
            "workshops": "workshops", "myths": "myths",
            "wild_nature": "nature", "wildlife": "animals", "far_seas": "sea"}
    for pool, cat in want.items():
        assert cal["pools"][pool]["category"] == cat, (pool, cal["pools"][pool])


def test_softer_judge_year_round_not_season_gated():
    """A summer scene under a YEAR-ROUND theme passes; a summer/autumn scene under
    a winter theme is the only season reject (spring/none still pass)."""
    from pipeline import quality_check as qc
    spec_nature = _spec(theme="wild_nature")
    out = qc._normalise({"score": 8, "season": "summer", "flaws": {}}, spec_nature)
    assert not out["season_mismatch"] and qc.passed(out)
    spec_winter = _spec(theme="winter")
    summer = qc._normalise({"score": 8, "season": "summer", "flaws": {}}, spec_winter)
    assert summer["season_mismatch"] and not qc.passed(summer)
    spring = qc._normalise({"score": 8, "season": "spring", "flaws": {}}, spec_winter)
    assert not spring["season_mismatch"] and qc.passed(spring)


def test_softer_judge_soft_flaws_lower_pieces_not_reject():
    """Twin/flat/dominant no longer reject; they cap max_pieces via puzzle_check."""
    from pipeline import quality_check as qc, puzzle_check as pz
    out = qc._normalise({"score": 8, "season": "none",
                         "flaws": {"flat_zones": True}}, _spec(theme="wild_nature"))
    assert qc.passed(out)   # flat_zones is no longer a hard reject
    assert pz.pieces_cap_from_metrics({"twin_fraction": 0.85}) == 96
    assert pz.pieces_cap_from_metrics({"twin_fraction": 0.0, "dominant_tone": 0.0,
                                       "flat_fraction": 0.0}) == 500


def test_theme_minimums_cover_every_theme():
    """select_diverse gives each batch theme at least one slot."""
    from pipeline import creative_director as cd
    themes = ["japan", "cars", "cyberpunk", "wildlife", "wild_nature", "winter"]
    ideas = []
    for i, t in enumerate(themes * 3):   # 18 ideas, best-first
        ideas.append(_idea(f"{t} scene {i}", theme=t, category="nature",
                           profile=prompts.COMPOSITION_KEYS[i % 10],
                           score=9 - i * 0.1))
    ideas.sort(key=lambda x: x.score, reverse=True)
    cd.select_diverse(ideas, 12, winter=True)
    chosen_themes = {i.theme for i in ideas if i.chosen}
    for t in themes:
        assert t in chosen_themes, (t, chosen_themes)


def test_wave2_pools_and_categories():
    """pets/travel/transport/space/art are categories with pools; cars kept."""
    from pipeline import validate_catalog
    cats = validate_catalog.valid_categories()
    for k in ("pets", "travel", "transport", "space", "art", "cars"):
        assert k in cats, k
    cal = prompts.load_calendar()
    for p in ("transport", "pets", "travel", "space", "art"):
        assert cal["pools"][p]["category"] == p, p


def test_transport_triggers_vehicle_directive():
    """Trains/ships/airships/balloons are fictional-design-gated like cars."""
    for s in ("a fictional express train on a viaduct", "a tall sailing ship",
              "an ornate airship and gondola", "hot-air balloons over hills"):
        assert prompts.is_vehicle_subject(s), s
    pos = prompts._assemble_positive("a fictional express train", "wide",
                                     {"prompt": "x"}, prompts.OWN_PALETTE,
                                     composition="c", lighting="l")
    assert "original fictional" in pos.lower()


def test_curated_style_pin_honoured():
    """A curated subject can pin its render style (for art pastiches)."""
    import tempfile, os
    yml = ("- subject: an original impressionist garden\n"
           "  theme: art\n  style: painterly\n"
           "- subject: a fictional express train\n  theme: transport\n")
    fd, path = tempfile.mkstemp(suffix=".yaml")
    os.write(fd, yml.encode()); os.close(fd)
    from pipeline import run as runmod
    ideas = runmod._load_subjects(path)
    os.unlink(path)
    assert ideas[0].style_key == "painterly" and ideas[1].style_key == ""
    specs = prompts.build_batch(2, ideas=ideas, when=__import__("datetime").date(2026, 7, 1))
    art = [s for s in specs if s.category == "art"][0]
    assert art.style["key"] == "painterly"


def test_cyberpunk_style_registered():
    styles = prompts.styles_by_key(prompts.load_styles())
    assert "cyberpunk_neon" in styles
    s = styles["cyberpunk_neon"]
    assert s.get("weight") == 2 and s.get("own_palette") is True
    assert s.get("pilot_subject")
    assert "cyberpunk_neon" in quality_check.VALID_STYLE


# --- item 4: judge max_pieces ------------------------------------------------
def test_max_pieces_validated_and_defaulted():
    assert quality_check._pick_pieces(280) == 280
    assert quality_check._pick_pieces(999) == quality_check.DEFAULT_MAX_PIECES
    assert quality_check._pick_pieces(None) == quality_check.DEFAULT_MAX_PIECES


def test_catalog_entry_carries_max_pieces():
    from pipeline import catalog_writer

    class _Spec:
        pid = "winter_x_01"; theme = "winter"; category = "seasonal"
        category_ru = "Сезонное"; category_en = "Seasonal"; subject = "a scene"
        style = {"key": "folk"}; palette = {"key": "snow_white"}
        time = {"key": "day"}; composition_profile = "panoramic"
    qc = {"title_ru": "Тест", "title_en": "Test", "tags": ["a"],
          "max_pieces": 500, "max_pieces_reason": "dense detail edge to edge"}
    e = catalog_writer.entry(_Spec(), qc, full_rel="images/x.webp",
                             thumb_rel="previews/x.webp")
    assert e["max_pieces"] == 500
    assert e["max_pieces_reason"]


# --- item 5: fine (12x16) twin metric ---------------------------------------
def test_metrics_has_fine_twin_grid():
    m = puzzle_check.metrics(_png())
    assert "twin_fraction_fine" in m
    assert 0.0 <= m["twin_fraction_fine"] <= 1.0
    # a flat image: both grids report near-total twinning, but it is NOT a reject
    verdict = puzzle_check.assess_puzzle(_png())
    assert "twin_fraction_fine" in verdict
