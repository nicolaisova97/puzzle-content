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

# --- v3.1 batch-diversity vocab ----------------------------------------------
# Suggested palette families (the director tags each idea with one; used to keep
# a batch from collapsing onto a single colour world).
PALETTE_FAMILIES = [
    "green monochrome", "sand terracotta ochre", "turquoise and coral",
    "red and black", "violet and yellow", "contrasting pastel", "earthy",
    "blue and amber", "cold blue grey", "warm neutral",
]
# World types (the director tags a primary world; caps keep architecture and
# water from dominating — recipe v3.1 wants more nature/animals/workshops/
# mechanics/fantasy landscapes/object compositions instead).
WORLD_TYPES = [
    "architecture", "water", "nature", "animals", "workshop", "mechanics",
    "fantasy_landscape", "objects", "interior", "character",
]
_ARCH_WORDS = {
    "building", "buildings", "city", "cityscape", "town", "street", "market",
    "bazaar", "tower", "temple", "shrine", "cathedral", "church", "castle",
    "palace", "bridge", "house", "rooftop", "rooftops", "village", "station",
    "architecture", "plaza", "courtyard", "monastery", "fortress", "skyline",
    "alley", "facade", "facades", "houses", "cottage", "lighthouse"}
_WATER_WORDS = {
    "sea", "ocean", "river", "lake", "waterfall", "reef", "underwater",
    "harbour", "harbor", "bay", "pond", "canal", "lagoon", "coast",
    "coastline", "waves", "reflection", "reflections", "marina", "dock",
    "pier", "fjord", "waterway", "flooded", "stream", "seascape"}
_BLUE_WORDS = {"blue", "teal", "turquoise", "cyan", "indigo", "navy", "azure",
               "cerulean"}
_AMBER_WORDS = {"amber", "orange", "gold", "golden", "yellow", "honey"}
_RED_WORDS = {"red", "crimson", "scarlet", "ruby", "vermilion", "coral"}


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
    palette_family: str = ""
    world: str = ""
    chosen: bool = False

    @property
    def score(self) -> float:
        return (self.wow + self.puzzle) / 2.0

    def _words(self) -> set:
        text = " ".join([self.subject, self.world] + [str(m) for m in self.motifs])
        return set(text.lower().replace("/", " ").replace(",", " ").split())

    @property
    def is_vehicle(self) -> bool:
        return is_vehicle_subject(self.subject) or any(
            is_vehicle_subject(str(m)) for m in self.motifs)

    @property
    def is_snow(self) -> bool:
        w = f"{self.weather} {self.subject}".lower()
        return "snow" in w or "blizzard" in w

    @property
    def is_architecture(self) -> bool:
        return self.world == "architecture" or bool(self._words() & _ARCH_WORDS)

    @property
    def is_water(self) -> bool:
        return self.world == "water" or bool(self._words() & _WATER_WORDS) \
            or "reflection" in f"{self.lighting} {self.weather}".lower()

    @property
    def _colors(self) -> set:
        txt = " ".join(str(c) for c in self.dominant_colors) + " " + self.palette_family
        return set(txt.lower().replace("+", " ").replace("/", " ").split())

    @property
    def is_blue_amber(self) -> bool:
        c = self._colors
        return bool(c & _BLUE_WORDS) and bool(c & _AMBER_WORDS)

    @property
    def has_red_accent(self) -> bool:
        return bool((self._colors | {slugify(str(m)) for m in self.motifs})
                    & _RED_WORDS)

    @property
    def is_seasonal(self) -> bool:
        return self.category == "seasonal"

    @property
    def overused_keys(self) -> set:
        """Overused winter-cliché / easter-egg motifs that must appear at most
        once per batch (recipe v3.1): red berries, camellia, the hidden cat."""
        text = (self.subject + " " + " ".join(str(m) for m in self.motifs)).lower()
        words = set(text.replace(",", " ").replace(".", " ").split())
        keys = set()
        if "berr" in text:
            keys.add("berries")
        if "camellia" in text:
            keys.add("camellia")
        if {"cat", "cats", "kitten", "kitty"} & words:
            keys.add("cat")
        return keys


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
    "decoration across images. When the season is WINTER keep cold cues (frost, "
    "ice, cold light, winter clothing) and never use golden autumn foliage or red "
    "maple leaves; snow is optional.\n"
    "BATCH DIVERSITY across the set you return:\n"
    "- WORLDS: do not make most ideas buildings or cityscapes and do not lean on "
    "water. At most about three architecture scenes and at most about two "
    "water/reflection scenes per eight; favour nature without buildings, animals in "
    "their habitat, workshops and mechanisms, fantastical landscapes and "
    "arrangements of objects. Tag each idea's primary `world`.\n"
    "- PALETTE FAMILIES: give the set varied colour worlds (e.g. green monochrome; "
    "sand/terracotta/ochre; turquoise and coral; red and black; violet and yellow; "
    "contrasting pastel; earthy). Tag each idea with a `palette_family`. A "
    "blue + warm-amber-light contrast is striking but use it at most twice, and a "
    "red accent must NOT appear in every picture.\n"
    "- RENDERING TECHNIQUE comes from each picture's art STYLE (clean graphic flat "
    "art, print/poster, naturalistic painting, loose brushwork, cel animation, "
    "geometric vector, line art). Do NOT turn every idea into an ornamental "
    "decorated postcard; let calmer, cleaner treatments appear too.\n"
    "HARD LIMITS (App Store): NO text, letters, logos, brand names or badges. NO "
    "existing copyrighted characters, mascots or celebrity likenesses — ORIGINAL "
    "characters only (describe their looks/clothes/props, never a named hero). "
    "VEHICLES must be ENTIRELY ORIGINAL fictional designs: never write a real "
    "class or era cue such as 'Japanese sports coupe', '1990s', 'retro supercar', "
    "'muscle car' or any make/model — describe an invented silhouette instead, and "
    "use at most about TWO vehicles per twelve pictures. Public-domain MYTHOLOGY is allowed "
    "(Anubis, dragons, kitsune, vikings, samurai, phoenixes). No blood, gore or "
    "horror (dark and dramatic is fine, scary is not).\n"
    "Composition ideas to draw on as TECHNIQUES (do not copy literally): a house "
    "in an isometric cut-away; a workshop seen from directly overhead; a coral "
    "reef filling the whole frame with no sky; a crowded medieval market.\n"
    "THEME POOLS to draw on (put the POOL NAME in the idea's theme; it maps to an "
    "app category automatically — do NOT output a category): japan (temples, "
    "gardens, alleys, onsen, markets — year-round); cars (ONLY original fictional "
    "designs, the IP rules above still apply); wild_nature (nature without people); "
    "wildlife (animals in their natural habitat); cyberpunk (neon multi-level "
    "future cities → the Future category); workshops (inventor's workshops, forges, "
    "curiosity shops, brass machines, tabletops of mechanical objects); myths "
    "(original mythology & legend scenes — jackal-headed gods, dragons, fox-spirits, "
    "vikings, phoenixes); plus the older worlds (seascapes, imaginative/fantasy "
    "landscapes, cities, cosy interiors).\n"
    "BATCH MIX: only about ONE THIRD of the batch should be the current SEASON "
    "(now winter); the other two thirds are YEAR-ROUND themes, spread ACROSS the "
    "pools so japan, cars, wildlife, wild_nature, cyberpunk and myths each appear. "
    "OBJECT, INTERIOR and MECHANISM scenes are season-neutral — give them a "
    "year-round theme (workshops, myths, fantasy, …), NEVER a winter/seasonal "
    "theme, so the season judge does not gate them.\n"
    "NEVER splice incompatible things (e.g. a village AND an underwater scene). "
    "You MAY hide a single cat easter egg in AT MOST ONE idea of the batch — not "
    "in every picture; likewise do NOT fall back on red berries or camellia "
    "flowers as default decoration (at most once across the whole batch)."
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
    """Mark `chosen` on the best n_needed ideas while enforcing batch diversity.

    Recipe v3 caps: a composition profile appears at most twice, snow is at most
    half of a winter batch, vehicles at most ~1 per 10, repeated motifs capped.
    Recipe v3.1 adds WORLD and PALETTE balance: architecture at most ~3/8 of the
    batch, water/reflections at most ~2/8, a "blue + amber light" contrast at
    most 2, a red accent not in every picture, no single palette family
    dominating, ~1/3 of the batch seasonal (the rest year-round), vehicles at
    most ~2/12, and the red-berries / camellia / hidden-cat clichés at most once.
    `ideas` must be sorted best-first. Constraints relax in tiers so
    we always reach n_needed when enough ideas exist; the hard App-Store-ish
    limits (vehicles, winter snow) hold until the very last tier."""
    n = n_needed
    profile_cap = 2
    car_cap = max(1, round(n * 2 / 12))        # ≤ ~2 vehicles per 12 (v3.1)
    snow_cap = n // 2 if winter else n
    motif_cap = 2
    arch_cap = max(1, round(n * 3 / 8))        # architecture ≤ ~3 of 8
    water_cap = max(1, round(n * 2 / 8))       # water/reflections ≤ ~2 of 8
    blue_amber_cap = max(2, round(n * 2 / 8))  # blue+amber contrast ≤ 2 of 8
    red_cap = max(1, round(n * 0.6))           # red accent not in every picture
    family_cap = max(2, round(n * 3 / 8))      # one palette family ≤ ~3 of 8
    seasonal_cap = max(1, round(n / 3))        # ~1/3 seasonal, ~2/3 year-round
    overused_cap = 1                           # red berries / camellia / cat ≤1

    prof_n: dict[str, int] = {}
    motif_n: dict[str, int] = {}
    fam_n: dict[str, int] = {}
    over_n: dict[str, int] = {}
    cars = snow = arch = water = blue_amber = red = seasonal = chosen = 0

    def take(it: Idea) -> None:
        nonlocal cars, snow, arch, water, blue_amber, red, seasonal, chosen
        it.chosen = True
        chosen += 1
        prof_n[it.composition_profile] = prof_n.get(it.composition_profile, 0) + 1
        for m in it.motifs:
            motif_n[slugify(str(m))] = motif_n.get(slugify(str(m)), 0) + 1
        for ok in it.overused_keys:
            over_n[ok] = over_n.get(ok, 0) + 1
        if it.palette_family:
            fam = slugify(it.palette_family)
            fam_n[fam] = fam_n.get(fam, 0) + 1
        cars += 1 if it.is_vehicle else 0
        snow += 1 if it.is_snow else 0
        arch += 1 if it.is_architecture else 0
        water += 1 if it.is_water else 0
        blue_amber += 1 if it.is_blue_amber else 0
        red += 1 if it.has_red_accent else 0
        seasonal += 1 if it.is_seasonal else 0

    # `active` names the constraints enforced in a tier; later tiers drop the
    # softer ones so a shortfall still fills. Vehicles+snow stay until tier 4.
    def blocked(it: Idea, active: set) -> bool:
        if "profile" in active and it.composition_profile and \
                prof_n.get(it.composition_profile, 0) >= profile_cap:
            return True
        if "motif" in active and \
                any(motif_n.get(slugify(str(m)), 0) >= motif_cap for m in it.motifs):
            return True
        if "family" in active and it.palette_family and \
                fam_n.get(slugify(it.palette_family), 0) >= family_cap:
            return True
        if "blue_amber" in active and it.is_blue_amber and blue_amber >= blue_amber_cap:
            return True
        if "red" in active and it.has_red_accent and red >= red_cap:
            return True
        if "seasonal" in active and it.is_seasonal and seasonal >= seasonal_cap:
            return True
        if "overused" in active and \
                any(over_n.get(k, 0) >= overused_cap for k in it.overused_keys):
            return True
        if "arch" in active and it.is_architecture and arch >= arch_cap:
            return True
        if "water" in active and it.is_water and water >= water_cap:
            return True
        if "car" in active and it.is_vehicle and cars >= car_cap:
            return True
        if "snow" in active and it.is_snow and snow >= snow_cap:
            return True
        return False

    # THEME MINIMUMS (v3.1++): before the diversity fill, guarantee that EVERY
    # theme present in the batch contributes at least one picture — so Japan,
    # cars, cyberpunk/future, animals and nature are never crowded out by the
    # world/palette caps. We take the best (ideas are best-first) idea of each
    # theme, still honouring the hard limits (vehicles, winter snow, seasonal
    # share). The tiered diversity fill below then completes the batch to n.
    hard = {"car", "snow", "seasonal"}
    covered: set[str] = set()
    for it in ideas:
        if chosen >= n:
            return
        t = getattr(it, "theme", "") or ""
        if not t or t in covered or it.chosen or blocked(it, hard):
            continue
        take(it)
        covered.add(t)

    tiers = [
        {"profile", "motif", "family", "blue_amber", "red", "seasonal",
         "overused", "arch", "water", "car", "snow"},
        {"seasonal", "overused", "arch", "water", "car", "snow"},  # firm limits
        {"overused", "car", "snow"},        # keep hard + no-repeat-cliché
        set(),                              # last resort: fill the batch
    ]
    for active in tiers:
        for it in ideas:
            if chosen >= n:
                return
            if it.chosen or blocked(it, active):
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
        "profile for everything. Vary the WORLDS, palette families, motifs and "
        "colour combinations across the set (at most ~3 architecture and ~2 "
        "water/reflection scenes per eight; a red accent not in every idea; a "
        "blue+amber contrast at most twice; only ~1/3 of the set seasonal/winter, "
        "the rest year-round themes; object/interior/mechanism scenes use a "
        "year-round theme, never winter). Return STRICT JSON: {\"ideas\":[{"
        "\"subject\": one concrete scene in a short sentence, "
        "\"theme\": one of the theme keys above, "
        f"\"composition_profile\": one of ({profiles}), "
        f"\"world\": one of ({', '.join(WORLD_TYPES)}), "
        f"\"palette_family\": a short colour-family label (e.g. {', '.join(PALETTE_FAMILIES[:7])}), "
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
            motifs=[str(m).lower() for m in d.get("motifs", [])][:4],
            palette_family=str(d.get("palette_family", "")).strip().lower(),
            world=str(d.get("world", "")).strip().lower()))
    return [i for i in out if i.subject]


def _stub(themes, n_ideas, seed) -> list[Idea]:
    """Deterministic offline ideas: expand the calendar subjects with varied
    profiles/viewpoints and pseudo-scores so --dry-run exercises selection +
    reporting (incl. the diversity pass)."""
    views = ["top-down overhead composition", "extreme close-up",
             "cosy interior looking out", "wide panoramic landscape",
             "low-angle perspective"]
    lights = ["clear cold daylight", "overcast soft light", "interior lamplight",
              "blue-hour dusk", "bright midday"]
    weathers = ["snow", "clear", "frost", "overcast", "dry cold"]
    colorsets = [["blue", "white", "grey"], ["green", "moss", "slate"],
                 ["sand", "terracotta", "ochre"], ["turquoise", "coral", "cream"],
                 ["red", "black", "gold"], ["violet", "yellow", "navy"],
                 ["blue", "amber", "charcoal"]]
    # Distinct (theme, subject) list, iterated SUBJECT-FIRST so each step lands on
    # a different subject (viewpoint only rotates). If the pool were subject-major
    # — all viewpoints of one subject consecutive — a run of n_ideas indices would
    # cover only n_ideas/len(views) subjects, and the dedup (first 40 chars, which
    # drops the trailing viewpoint) would collapse them, starving select_diverse.
    subs = [(k, s) for k, t, _ in themes for s in t.get("subjects", [])]
    out = []
    i = 0
    while len(out) < n_ideas and subs:
        k, s = subs[(i * 7 + seed) % len(subs)]
        v = views[(i + seed) % len(views)]
        h = int(hashlib.sha256(f"{s}{v}{i}{seed}".encode()).hexdigest(), 16)
        out.append(Idea(
            subject=f"{s} ({v})",
            theme=k, category="", viewpoint=v,
            wow=5 + h % 6, puzzle=5 + (h // 7) % 6, note="stub idea",
            composition_profile=COMPOSITION_KEYS[(i + seed) % len(COMPOSITION_KEYS)],
            lighting=lights[(i + seed) % len(lights)],
            weather=weathers[(i + seed) % len(weathers)],
            dominant_colors=colorsets[(i + seed) % len(colorsets)],
            motifs=[f"motif{(i + seed) % 5}", f"motif{(i + seed + 2) % 5}"],
            palette_family=PALETTE_FAMILIES[(i + seed) % len(PALETTE_FAMILIES)],
            world=WORLD_TYPES[(i + seed) % len(WORLD_TYPES)]))
        i += 1
    return out
