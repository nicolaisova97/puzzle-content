"""Recipe v3.1: world/palette batch caps, winter!=autumn cues, the judge's
max_pieces recommendation, the fine (12x16) twin metric, and the uniform-zone /
mirror-symmetry prompt guidance."""
import io

from PIL import Image

from pipeline import prompts, puzzle_check, quality_check
from pipeline.creative_director import Idea, select_diverse


def _idea(subject, *, world="nature", family="earthy", colors=None,
          profile="panoramic", score=8, weather="clear"):
    return Idea(subject=subject, theme="winter", category="seasonal",
                viewpoint="wide", wow=score, puzzle=score, note="",
                composition_profile=profile, lighting="daylight", weather=weather,
                dominant_colors=colors or ["grey", "white"],
                palette_family=family, world=world)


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
