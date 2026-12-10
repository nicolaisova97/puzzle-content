"""Creative director: the step BEFORE generation.

An OpenAI text model brainstorms ~3-4× more picture ideas than needed (from the
week's themes + calendar), and scores each 1-10 on two axes:
  - wow     : "wow, I want to assemble this"
  - puzzle  : "interesting to assemble as a puzzle" (many varied areas and small
              details, NO large plain/solid zones)
The best, non-duplicate ideas go to generation. Good ideas favour unusual
viewpoints (top-down, close-up), living moments (animals/people in action),
atmospheric places, and little easter eggs (a hidden cat). Bad ideas splice
incompatible things (a village AND underwater).

Ideas, scores and the selection are returned for the run report + PR gallery.
--dry-run uses an offline stub (no API, no key).
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass

from . import config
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
    chosen: bool = False

    @property
    def score(self) -> float:
        return (self.wow + self.puzzle) / 2.0


_SYSTEM = (
    "You are the creative director for a jigsaw-PUZZLE app. The look is striking "
    "'wallpaper art': one strong focal subject with a clear silhouette, dramatic "
    "light, a saturated but limited palette, crisp graphic edges — epic and "
    "cinematic, not childish. Every idea is ONE single portrait scene, rich in "
    "varied small detail across the WHOLE frame.\n"
    "Composition rules (recipe v2):\n"
    "- A focal subject + a foreground framing element (branch, gate, column, "
    "leaves) + a background landmark (mountain, city, giant sun/moon).\n"
    "- The sky is never empty (clouds, rays, birds, petals, stars) and is at most "
    "~30% of the frame; dark zones at most ~25%. Night is fine WITH lights, neon "
    "and reflections.\n"
    "- Repeating elements must VARY (different cats, windows, lanterns) so pieces "
    "aren't twins. A huge textured sun/moon disc and wet reflective surfaces are "
    "signature devices. No fog, haze, bokeh or blur.\n"
    "Hard limits (App Store): NO text, letters, logos, brand names or badges. "
    "NO existing copyrighted characters, mascots or celebrity likenesses — "
    "ORIGINAL characters only (e.g. 'a young traveller with a lantern', never a "
    "named hero). Vehicles are FICTIONAL and unbranded ('a generic 1990s "
    "Japanese sports coupe, no logos'). Public-domain MYTHOLOGY is allowed "
    "(Anubis, dragons, kitsune, vikings, samurai, phoenixes). No blood, gore or "
    "horror (dark and dramatic is fine, scary is not).\n"
    "Subject worlds to favour (map to the given theme keys, do NOT invent "
    "categories): Japan (temples, torii, sakura, red maple, Fuji, Kyoto streets); "
    "fictional cars & garages; myths & legends; funny animals (seen from below, "
    "close-up with a flower, crowds of cats/owls/penguins); neon rain-wet city; "
    "big sun/moon sunsets. In winter batches render these with snow and New Year "
    "lights. Favour unusual viewpoints (top-down, close-up, low angle) and a "
    "small delightful easter egg (a hidden cat). NEVER splice incompatible things "
    "together (e.g. a village AND an underwater scene)."
)


def brainstorm(themes: list[tuple], n_needed: int, existing_titles: list[str],
               *, oversample: float = None, dry_run: bool = False,
               seed: int = 0) -> list[Idea]:
    oversample = oversample or config.CD_OVERSAMPLE
    n_ideas = max(n_needed + 2, int(round(n_needed * oversample)))
    cat_of = {k: t.get("category", "seasonal") for k, t, _ in themes}
    if dry_run:
        ideas = _stub(themes, n_ideas, seed)
    else:
        ideas = _ask_model(themes, n_ideas, existing_titles, cat_of)
    # Normalise categories, dedup, rank, choose the best n_needed.
    seen: set[str] = set()
    uniq: list[Idea] = []
    for it in ideas:
        it.category = cat_of.get(it.theme, it.category or "seasonal")
        key = slugify(it.subject)[:40]
        if key in seen:
            continue
        seen.add(key)
        uniq.append(it)
    uniq.sort(key=lambda i: i.score, reverse=True)
    for i in uniq[:n_needed]:
        i.chosen = True
    return uniq


def chosen(ideas: list[Idea]) -> list[Idea]:
    return [i for i in ideas if i.chosen]


def _ask_model(themes, n_ideas, existing_titles, cat_of) -> list[Idea]:
    from openai import OpenAI
    client = OpenAI()
    theme_lines = "\n".join(
        f"- {k} (category {cat_of[k]}): e.g. "
        + "; ".join(t.get("subjects", [])[:3]) for k, t, _ in themes)
    instr = (
        f"Brainstorm {n_ideas} DISTINCT picture ideas for these themes:\n"
        f"{theme_lines}\n\n"
        "Return STRICT JSON: {\"ideas\":[{\"subject\": one concrete scene in a "
        "short sentence, \"theme\": one of the theme keys above, \"viewpoint\": a "
        "short viewpoint phrase, \"wow\": 1-10, \"puzzle\": 1-10, \"note\": why "
        "it's good to assemble}]}. Avoid these existing titles: "
        f"{', '.join(existing_titles[:60])}."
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
            note=str(d.get("note", ""))[:160]))
    return [i for i in out if i.subject]


def _stub(themes, n_ideas, seed) -> list[Idea]:
    """Deterministic offline ideas: expand the calendar subjects with viewpoints
    and pseudo-scores so --dry-run exercises selection + reporting."""
    pool = []
    for k, t, _ in themes:
        for s in t.get("subjects", []):
            pool.append((k, s))
    views = ["top-down view", "close-up", "cosy interior", "wide view",
             "low angle"]
    out = []
    i = 0
    while len(out) < n_ideas and pool:
        k, s = pool[i % len(pool)]
        h = int(hashlib.sha256(f"{s}{i}{seed}".encode()).hexdigest(), 16)
        out.append(Idea(subject=f"{s} ({views[(i + seed) % len(views)]})",
                        theme=k, category="", viewpoint=views[(i + seed) % 5],
                        wow=5 + h % 6, puzzle=5 + (h // 7) % 6,
                        note="stub idea"))
        i += 1
    return out
