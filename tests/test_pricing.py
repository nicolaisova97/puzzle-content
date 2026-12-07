"""Deterministic pricing: ~20% of a batch is paid (150 for the best by wow, 120
for the rest of the paid set), everything else is free. Run: `python -m pytest`."""
from types import SimpleNamespace

from pipeline.pricing import PAID_FRACTION, apply_prices, assign_prices, wow_score


def test_fraction_and_tiers():
    scored = [(f"id{i:02d}", float(i)) for i in range(11)]  # id10 highest wow
    prices = assign_prices(scored)
    paid = {k: v for k, v in prices.items() if v > 0}
    assert len(paid) == round(PAID_FRACTION * 11) == 2
    assert sorted(paid.values()) == [120, 150]
    assert prices["id10"] == 150          # best wow -> top tier
    assert prices["id09"] == 120          # next -> lower paid tier


def test_rest_are_free():
    scored = [(f"id{i:02d}", float(i)) for i in range(11)]
    prices = assign_prices(scored)
    for i in range(9):                    # bottom 9 are free
        assert prices.get(f"id{i:02d}", 0) == 0


def test_deterministic_tiebreak():
    scored = [("b", 5.0), ("a", 5.0), ("c", 9.0), ("d", 1.0), ("e", 2.0)]
    p1 = assign_prices(scored)
    p2 = assign_prices(list(reversed(scored)))
    assert p1 == p2                       # order-independent
    assert p1["c"] == 150                 # clear top


def test_apply_prices_never_marks_pro():
    """Paid pictures are COIN purchases, not Pro-only: apply_prices sets a price
    but must leave flags.isPro False for every entry (there is no Pro-only
    content today, and the app treats a priced isPro item as a coin purchase)."""
    entries = [{"id": f"id{i:02d}", "_qc": {"score": i}} for i in range(11)]
    apply_prices(entries)
    paid = [e for e in entries if e["price"] > 0]
    assert len(paid) == 2                 # ~20% of 11 are paid
    for e in entries:
        assert e["flags"]["isPro"] is False


def test_apply_prices_clears_a_stale_pro_flag():
    """Even on a PAID entry that arrives with isPro already True, apply_prices
    clears it (the old pipeline set isPro = price > 0; that must not come back)."""
    entries = [{"id": f"id{i:02d}", "_qc": {"score": i},
                "flags": {"isPro": True}} for i in range(11)]
    apply_prices(entries)
    assert entries[-1]["price"] > 0       # id10 is paid…
    for e in entries:
        assert e["flags"]["isPro"] is False  # …yet never Pro


def test_wow_rewards_rich_varied_images():
    rich = {"_qc": {"score": 9}, "_puzzle": {"color_zones": 8,
            "twin_fraction": 0.3, "dominant_tone": 0.4, "sharpness": 400}}
    dull = {"_qc": {"score": 6}, "_puzzle": {"color_zones": 3,
            "twin_fraction": 0.95, "dominant_tone": 0.9, "sharpness": 120}}
    assert wow_score(rich) > wow_score(dull)


def test_entry_no_availability():
    from pipeline import catalog_writer
    spec = SimpleNamespace(
        pid="x_01", category="seasonal", category_ru="Сезонное",
        category_en="Seasonal", subject="x", theme="new_year",
        style={"key": "photo"}, palette={"key": "warm"}, time={"key": "day"},
        available_from="2026-12-15", available_to="2027-01-10")
    e = catalog_writer.entry(spec, {"title_ru": "a", "title_en": "b",
                                    "tags": ["t"]},
                             full_rel="images/x.webp", thumb_rel="previews/x.webp")
    assert "availableFrom" not in e and "availableTo" not in e
