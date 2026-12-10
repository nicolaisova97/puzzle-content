# SnapPuzzle — image style guide (recipe v2, 2026-12-10)

Pictures are **jigsaw puzzles**, so they must be rich in small, distinct detail
and avoid large flat areas. They are shown in **portrait 2:3** (1024×1536).

The look (from 20 user references) is striking **"wallpaper art"**: one strong
focal subject with a clear silhouette, dramatic light (sunset, huge sun disc,
neon, fire, rim light, wet reflections), a saturated but **limited** palette
(2–3 dominant colours + one accent), and crisp graphic edges. Epic and
cinematic, **not childish** (the naive_poster pilot was abandoned for this).

## Hard requirements (every image)

- **Portrait 2:3**, one single scene per image — no collage, no split panels.
- **Lots of fine detail** spread across the frame; **no large empty/solid/dark
  zones** that would make featureless puzzle pieces. Sky ≤ ~30% and never empty;
  dark zones ≤ ~25%.
- **No text, letters, numbers, logos, brand names, badges, number-plate
  characters, watermarks or signatures.**
- **No existing copyrighted characters, mascots or celebrity likenesses** —
  original characters only. **Vehicles are fictional and unbranded** (e.g.
  "generic 1990s Japanese sports coupe, no logos, no badges"). Public-domain
  **mythology is allowed** (Anubis, dragons, kitsune, vikings, samurai,
  phoenixes).
- **No blood, gore or horror** (dark & dramatic is fine, scary is not — App
  Store 4+/9+). Tasteful, family-friendly.

## Base block (prepended verbatim to every positive prompt)

> vertical 2:3 composition, one strong focal subject with a clear silhouette,
> placed in the lower or middle third, layered depth: detailed foreground
> framing element, rich midground, detailed background landmark; every area of
> the frame contains distinct shapes, textures and color variation; crisp sharp
> edges everywhere, deep focus, high micro-detail, dramatic directional light,
> saturated limited palette of 2–3 dominant colors plus one accent color,
> cinematic, wallpaper-quality, eye-catching.

## Negative prompt (appended verbatim to every prompt)

> no text, no letters, no words, no logos, no brand names, no badges, no license
> plate characters, no watermark, no signature, no existing copyrighted
> characters, no celebrity likeness, no blood, no gore, no horror, no fog, no
> haze, no mist, no blur, no bokeh, no depth-of-field blur, no large empty areas,
> no plain background, no vignette darkness

Extra puzzle-ability guards are also appended (collage, UI, deformed anatomy,
smoke/steam, bloom/glow/lens-flare, soft focus, whiteout, washed out, low
contrast, monochrome). `sunset / golden hour / oversaturated yellow` is added
only for **non-warm, non-own-palette** styles.

## Styles (recipe v2)

All of S1–S8 are **`own_palette: true`**: each carries its own colour world, so
the palette rotation is **not** mixed into them. Weights control the share in a
rotated batch. See `styles.yaml` for the verbatim EN prompt fragments.

| key | style | weight | notes |
|---|---|---|---|
| `cinematic_photo` | Cinematic photo | ×3 | most realistic; wet asphalt, petals, distant city, drawn clouds |
| `anime_scenic` | Anime scenic | ×3 | bright cel-shaded backgrounds; characters small / from behind |
| `detailed_cartoon` | Detailed cartoon | ×2 | hidden-object density — the best puzzle style; every corner filled |
| `ukiyo_poster` | Ukiyo-e poster | ×2 | cream paper filled with detail (≤20% empty cream), big red sun |
| `epic_fantasy_paint` | Epic mythology | ×1 | gold+turquoise, ornament background (never plain black), no gore |
| `synthwave_retro` | Synthwave | ×1 | neon, layered clouds, wet reflections; symbol-only signs |
| `popart_comic` | Pop-art comic | ×1 | halftone texture; original characters/scenes only |
| `layered_vector` | Layered vector | ×1 | use with care — needs ≥8 mountain layers + grain, no flat sky |
| `vintage_book` | Vintage book | ×1 | retained; rotating palette |
| `folk` | Folk art | ×1 | retained; rotating palette |

Retired (weight 0, kept only so the judge can classify older images):
`painterly`, `watercolor`, `stained_glass`.

## Composition rules (for the creative director & judge)

- Focal subject **+ foreground frame** (branch, torii, column, leaves) **+
  background landmark** (mountain, city, moon/sun).
- A **huge textured sun/moon disc** and **wet reflective surfaces** are signature
  devices — use often, but put texture *inside* the disc (cloud bands, gradient).
- **Repeating elements vary** (different cats, windows, lanterns) so puzzle
  pieces aren't near-twins.
- Dark "wallpaper" looks are gorgeous on screen but make 40 identical black
  pieces — keep dark ≤ ~25%.

## Subject worlds (map to EXISTING category keys — no new categories)

Japan · fictional cars & garages · myths & legends · funny animals · neon
rain-wet city · big sun/moon sunsets. In winter batches, render these with snow
and New Year lights (winter Japan, a car at a temple in snow, a neon city in
snowfall).

## Checks

- Local puzzle metrics (`puzzle_check.py`): sharpness, flat-fraction, colour
  zones, twin-fraction, dominant-tone, **dark-fraction** (dark is a *flag*, not a
  reject).
- Vision judge (`quality_check.py`): rejects text/logos, recognisable existing
  characters / real car marques (`flaws.ip`), gore (`flaws.gore`), collage, bad
  anatomy, big flat zones, and off-season scenes.
- **Default quality is `high`**; medium/high compare mode is off by default.
