"""Recipe v3: composition profiles, vehicle directive, and the creative-director
batch-diversity selection (profile cap, vehicle cap, winter snow cap)."""
import datetime as dt

from pipeline import prompts
from pipeline.creative_director import Idea, select_diverse


def test_composition_profile_injected_and_ten_profiles():
    assert len(prompts.COMPOSITION_KEYS) == 10
    specs = prompts.build_batch(6, forced_themes=["winter"],
                                when=dt.date(2026, 12, 20), seed=1)
    for s in specs:
        assert s.composition_profile in prompts.COMPOSITION_PROFILES
        assert "Composition:" in s.positive


def test_vehicle_directive_only_for_vehicle_subjects():
    assert prompts.is_vehicle_subject("a lone car on a bridge") is True
    assert prompts.is_vehicle_subject("a snowy pine forest") is False
    pos_car = prompts._assemble_positive(
        "a sleek car in a plaza", "wide view",
        {"prompt": "x"}, prompts.OWN_PALETTE, composition="c", lighting="l")
    pos_forest = prompts._assemble_positive(
        "a snowy pine forest", "wide view",
        {"prompt": "x"}, prompts.OWN_PALETTE, composition="c", lighting="l")
    assert "original fictional industrial design" in pos_car
    assert "original fictional industrial design" not in pos_forest


def _idea(subject, profile, *, score=8, weather="clear", motifs=None,
          category="nature"):
    # Default category is year-round so these profile/vehicle/snow tests are not
    # also constrained by the ~1/3-seasonal batch-mix cap (tested separately).
    return Idea(subject=subject, theme="nature", category=category,
                viewpoint="wide", wow=score, puzzle=score, note="",
                composition_profile=profile, lighting="daylight",
                weather=weather, motifs=motifs or [])


def test_select_diverse_caps_profile_to_two():
    ideas = [_idea(f"scene {i}", "panoramic") for i in range(6)]
    ideas += [_idea(f"other {i}", "architectural") for i in range(6)]
    select_diverse(ideas, 4, winter=False)
    chosen = [i for i in ideas if i.chosen]
    assert len(chosen) == 4
    prof = {}
    for i in chosen:
        prof[i.composition_profile] = prof.get(i.composition_profile, 0) + 1
    assert all(v <= 2 for v in prof.values()), prof


def test_select_diverse_limits_vehicles():
    profiles = prompts.COMPOSITION_KEYS
    ideas = [_idea(f"a fast car number {i}", profiles[i % 10], score=10)
             for i in range(8)]
    ideas += [_idea(f"a quiet forest {i}", profiles[i % 10], score=5)
              for i in range(8)]
    select_diverse(ideas, 8, winter=False)
    chosen = [i for i in ideas if i.chosen]
    cars = [i for i in chosen if i.is_vehicle]
    assert len(chosen) == 8
    assert len(cars) <= 1          # <= ~1 per 10


def test_select_diverse_caps_winter_snow_to_half():
    profiles = prompts.COMPOSITION_KEYS
    ideas = [_idea(f"snowy scene {i}", profiles[i % 10], score=10, weather="snow")
             for i in range(8)]
    ideas += [_idea(f"frosty city {i}", profiles[i % 10], score=6, weather="clear")
              for i in range(8)]
    select_diverse(ideas, 8, winter=True)
    chosen = [i for i in ideas if i.chosen]
    snow = [i for i in chosen if i.is_snow]
    assert len(chosen) == 8
    assert len(snow) <= 4          # at most half of a winter batch
