"""Warm-over-cap pictures go to RESERVE (not rejected); food is exempt."""
from pipeline.run import _enforce_diversity


def _e(id_, warmth, category="seasonal"):
    return {"id": id_, "warmth": warmth, "category": category}


def test_warm_over_cap_is_reserved_not_dropped():
    # 6 pictures, cap = floor(6/3) = 2 warm allowed among non-exempt.
    acc = [_e("c1", -0.1), _e("c2", 0.0),
           _e("w1", 0.30), _e("w2", 0.25), _e("w3", 0.20)]
    acc.append(_e("c3", 0.01))
    kept, reserved = _enforce_diversity(acc)
    kept_ids = {e["id"] for e in kept}
    res_ids = {e["id"] for e in reserved}
    # the two warmest stay, the coolest-over-cap warm is reserved
    assert "w1" in kept_ids and "w2" in kept_ids
    assert res_ids == {"w3"}
    # nothing is lost — kept + reserved == input
    assert len(kept) + len(reserved) == len(acc)


def test_food_is_exempt_from_warm_cap():
    acc = [_e("f1", 0.4, "food"), _e("f2", 0.4, "food"),
           _e("f3", 0.4, "food"), _e("f4", 0.4, "food")]
    kept, reserved = _enforce_diversity(acc)
    assert reserved == []           # food never reserved for warmth
    assert len(kept) == 4


def test_mixed_food_not_counted_but_others_reserved():
    acc = [_e("f1", 0.4, "food"), _e("f2", 0.4, "food"),
           _e("w1", 0.5), _e("w2", 0.45), _e("w3", 0.4), _e("c1", 0.0)]
    kept, reserved = _enforce_diversity(acc)
    # allowed = floor(6/3) = 2; 3 non-exempt warm -> 1 reserved (the coolest)
    assert {e["id"] for e in reserved} == {"w3"}
    assert all(e["category"] != "food" for e in reserved)
