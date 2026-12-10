"""Creative director: the step BEFORE generation (recipe v3).

An OpenAI text model brainstorms ~3-4× more picture ideas than needed (from the
week's themes + calendar), and for EACH idea it also chooses, by subject:
  - composition_profile : one of the 10 profiles (panoramic, architectural, …)
  - viewpoint           : a camera viewpoint that fits the subject
  - lighting / weather  : the light and the environmental state
  - dominant_colors / motifs : for batch-diversity bookkeeping
  - wow / puzzle (1-10) : "want to assemble" and "interesting to assemble"

The best ideas are then selected with a DIVERSITY pass (`select_diverse`) so a
batch is not eight variations of one composition: each composition profile
appears at most twice, snow is at most half of a winter batch, vehicles are at
most ~1 per 10 pictures, and repeated motifs/colour combos are pushed down.

Ideas, scores and the selection are returned for the run report + PR gallery.
--dry-run uses an offline stub (no API, no key).
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field

from . import config
from .prompts import COMPOSITION_KEYS, is_vehicle_subject
from .utils import slugify


@dataclass
class Idea:
    subject: str
    theme: str
    category: str
    viewpoint: str | None
    wow: int
    puzzle: int
    note: str
    composition_profile: str = ""
    lighting: str = ""
    weather: str = ""
    dominant_colors: list = field(default_factory=list)
    motifs: list = field(default_factory=list)
    chosen: bool = False

    @property
    def score(self) -> float:
        return (self.wow + self.puzzle) / 2.0

    @property
    def is_vehicle(self) -> bool:
        return is_vehicle_subject(self.subject) or any(
            is_vehicle_subject(str(m)) for m in self.motifs)

    @property
    def is_snow(self) -> bool:
        w = f"{self.weather} {self.subject}".lower()
        return "snow" in w or "blizzard" in w


_SYSTEM = (
    "You are the creative director for a jigsaw-PUZZLE app. The look is striking, "
    "detailed, high-contrast art — epic and cinematic, not childish. Every idea is "
    "ONE single portrait (2:3) scene.\n"
    "COMPOSITION DIVERSITY IS ESSENTIAL. Do NOT use a fixed composition template. "
    "Choose a composition that naturally fits the subject — edge-to-edge "
    "environmental scenes, architectural compositions, asymmetrical layouts, "
    "overhead scenes, close-up object arrangements, panoramas, interiors, "
    "character scenes, isometric or abstract-geometric compositions, or scenes "
    "with several distributed focal points. Foreground framing elements, "
    "decorative borders and background landmarks are OPTIONAL, never mandatory. "
    "Do NOT repeatedly place branches, arches, gates or columns in the corners.\n"
    "Sky and open areas should carry natural variation when appropriate; do NOT "
    "automatically add birds, clouds, stars, rays, petals or particles. Some "
    "compositions may feature a large open sky, water, walls or other calm "
    "regions — keep those interesting through texture and lighting, not clutter. "
    "Large sun/moon discs, reflective wet surfaces and dramatic sunsets are "
    "OPTIONAL — use them only when they truly fit, and do not reuse the same "
    "lighting or reflection motif across consecutive images. Explore diffused "
    "daylight, overcast skies, interior and side lighting, candlelight, window "
    "light, underground light and clear midday light.\n"
    "SEASONAL ADAPTATION: represent a season through environment, materials, "
    "vegetation, weather and light. Winter does NOT automatically mean "
    "snow-covered trees, falling snow, lanterns, red berries or holiday décor — "
    "winter can be a dry frozen landscape, a frost-covered city, an icy coast, an "
    "indoor winter scene or a clear cold mountain. Do not repeat the same seasonal "
    "decoration across images.\n"
    "HARD LIMITS (App Store): NO text, letters, logos, brand names or badges. NO "
    "existing copyrighted characters, mascots or celebrity likenesses — ORIGINAL "
    "characters only (describe their looks/clothes/props, never a named hero). "
    "VEHICLES must be ENTIRELY ORIGINAL fictional designs: never write a real "
    "class or era cue such as 'Japanese sports coupe', '1990s', 'retro supercar', "
    "'muscle car' or any make/model — describe an invented silhouette instead, and "
    "use at most ONE vehicle per ten pictures. Public-domain MYTHOLOGY is allowed "
    "(Anubis, dragons, kitsune, vikings, samurai, phoenixes). No blood, gore or "
    "horror (dark and dramatic is fine, scary is not).\n"
    "Composition ideas to draw on as TECHNIQUES (do not copy literally): a house "
    "in an isometric cut-away; a workshop seen from directly overhead; a coral "
    "reef filling the whole frame with no sky; a crowded medieval market.\n"
    "Favour varied subject worlds mapped to the given theme keys (do NOT invent "
    "categories): Japan; myths & legends; funny animals; cities and markets; "
    "nature and seascapes; cosy interiors; imaginative landscapes. NEVER splice "
    "incompatible things (e.g. a village AND an underwater scene). Give each idea a "
    "small easter egg where it fits (a hidden cat)."
)


def brainstorm(themes: list[tuple], n_needed: int, existing_titles: list[str],
               *, oversample: float = None, dry_run: bool = False,
               seed: int = 0) -> list[Idea]:
    oversample = oversample or config.CD_OVERSAMPLE
    n_ideas = max(n_needed + 3, int(round(n_needed * oversample)))
    cat_of = {k: t.get("category", "seasonal") for k, t, _ in themes}
    theme_keys = [k for k, _, _ in themes]
    winter = any(k in ("winter", "new_year", "christmas") for k in theme_keys)
    if dry_run:
        ideas = _stub(themes, n_ideas, seed)
    else:
        ideas = _ask_model(themes, n_ideas, existing_titles, cat_of)
    # Normalise categories + validate profile, dedup, rank, then DIVERSITY-select.
    seen: set[str] = set()
    uniq: list[Idea] = []
    for it in ideas:
        it.category = cat_of.get(it.theme, it.category or "seasonal")
        if it.composition_profile not in COMPOSITION_KEYS:
            it.composition_profile = ""
        key = slugify(it.subject)[:40]
        if key in seen:
            continue
        seen.add(key)
        uniq.append(it)
    uniq.sort(key=lambda i: i.score, reverse=True)
    select_diverse(uniq, n_needed, winter=winter)
    return uniq


def select_diverse(ideas: list[Idea], n_needed: int, *, winter: bool) -> None:
    """Mark `chosen` on the best n_needed ideas while enforcing batch diversity
    (recipe v3): a composition profile appears at most twice, snow is at most half
    of a winter batch, vehicles at most ~1 per 10, and repeated motifs are capped.
    `ideas` must already be sorted best-first. A second relaxed pass fills any
    shortfall so we always reach n_needed when enough ideas exist."""
    profile_cap = 2
    car_cap = max(1, round(n_needed / 10))
    snow_cap = n_needed // 2 if winter else n_needed
    motif_cap = 2

    prof_n: dict[str, int] = {}
    motif_n: dict[str, int] = {}
    cars = snow = chosen = 0

    def take(it: Idea) -> None:
        nonlocal cars, snow, chosen
        it.chosen = True
        chosen += 1
        prof_n[it.composition_profile] = prof_n.get(it.composition_profile, 0) + 1
        for m in it.motifs:
            mk = slugify(str(m))
            motif_n[mk] = motif_n.get(mk, 0) + 1
        cars += 1 if it.is_vehicle else 0
        snow += 1 if it.is_snow else 0

    for it in ideas:
        if chosen >= n_needed:
            break
        if it.composition_profile and prof_n.get(it.composition_profile, 0) >= profile_cap:
            continue
        if it.is_vehicle and cars >= car_cap:
            continue
        if it.is_snow and snow >= snow_cap:
            continue
        if any(motif_n.get(slugify(str(m)), 0) >= motif_cap for m in it.motifs):
            continue
        take(it)
    # Relaxed fill (keep only the hard car/snow caps) if constraints left a gap.
    if chosen < n_needed:
        for it in ideas:
            if chosen >= n_needed:
                break
            if it.chosen:
                continue
            if it.is_vehicle and cars >= car_cap:
                continue
            if it.is_snow and snow >= snow_cap:
                continue
            take(it)


def chosen(ideas: list[Idea]) -> list[Idea]:
    return [i for i in ideas if i.chosen]


def _ask_model(themes, n_ideas, existing_titles, cat_of) -> list[Idea]:
    from openai import OpenAI
    client = OpenAI()
    theme_lines = "\n".join(
        f"- {k} (category {cat_of[k]}): e.g. "
        + "; ".join(t.get("subjects", [])[:3]) for k, t, _ in themes)
    profiles = ", ".join(COMPOSITION_KEYS)
    instr = (
        f"Brainstorm {n_ideas} DISTINCT picture ideas for these themes:\n"
        f"{theme_lines}\n\n"
        "For EACH idea choose, by subject, a composition_profile (one of: "
        f"{profiles}) and a viewpoint that genuinely fit it — do NOT reuse one "
        "profile for everything. Vary the motifs and colour combinations across "
        "the set. Return STRICT JSON: {\"ideas\":[{"
        "\"subject\": one concrete scene in a short sentence, "
        "\"theme\": one of the theme keys above, "
        f"\"composition_profile\": one of ({profiles}), "
        "\"viewpoint\": a short viewpoint phrase, "
        "\"lighting\": a short lighting phrase, "
        "\"weather\": a short weather/environment phrase, "
        "\"dominant_colors\": [2-3 colour words], "
        "\"motifs\": [2-4 short motif keywords], "
        "\"wow\": 1-10, \"puzzle\": 1-10, "
        "\"note\": why it's good to assemble}]}. "
        f"Avoid these existing titles: {', '.join(existing_titles[:60])}."
    )
    resp = client.responses.create(
        model=config.CD_MODEL,
        input=[{"role": "user", "content": [
            {"type": "input_text", "text": _SYSTEM + "\n\n" + instr}]}],
        text={"format": {"type": "json_object"}},
    )
    data = json.loads(resp.output_text)
    out = []
    for d in data.get("ideas", []):
        out.append(Idea(
            subject=str(d.get("subject", "")).strip(),
            theme=str(d.get("theme", themes[0][0])),
            category="", viewpoint=(d.get("viewpoint") or None),
            wow=int(d.get("wow", 0)), puzzle=int(d.get("puzzle", 0)),
            note=str(d.get("note", ""))[:160],
            composition_profile=str(d.get("composition_profile", "")).strip(),
            lighting=str(d.get("lighting", "")).strip(),
            weather=str(d.get("weather", "")).strip(),
            dominant_colors=[str(c).lower() for c in d.get("dominant_colors", [])][:3],
            motifs=[str(m).lower() for m in d.get("motifs", [])][:4]))
    return [i for i in out if i.subject]


def _stub(themes, n_ideas, seed) -> list[Idea]:
    """Deterministic offline ideas: expand the calendar subjects with varied
    profiles/viewpoints and pseudo-scores so --dry-run exercises selection +
    reporting (incl. the diversity pass)."""
    pool = []
    for k, t, _ in themes:
        for s in t.get("subjects", []):
            pool.append((k, s))
    views = ["top-down overhead composition", "extreme close-up",
             "cosy interior looking out", "wide panoramic landscape",
             "low-angle perspective"]
    lights = ["clear cold daylight", "overcast soft light", "interior lamplight",
              "blue-hour dusk", "bright midday"]
    weathers = ["snow", "clear", "frost", "overcast", "dry cold"]
    out = []
    i = 0
    while len(out) < n_ideas and pool:
        k, s = pool[i % len(pool)]
        h = int(hashlib.sha256(f"{s}{i}{seed}".encode()).hexdigest(), 16)
        out.append(Idea(
            subject=f"{s} ({views[(i + seed) % len(views)]})",
            theme=k, category="", viewpoint=views[(i + seed) % len(views)],
            wow=5 + h % 6, puzzle=5 + (h // 7) % 6, note="stub idea",
            composition_profile=COMPOSITION_KEYS[(i + seed) % len(COMPOSITION_KEYS)],
            lighting=lights[(i + seed) % len(lights)],
            weather=weathers[(i + seed) % len(weathers)],
            dominant_colors=["blue", "white", "grey"],
            motifs=[f"motif{(i + seed) % 5}", f"motif{(i + seed + 2) % 5}"]))
        i += 1
    return out
