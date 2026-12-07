# SnapPuzzle — image style guide

Pictures are **jigsaw puzzles**, so they must be rich in small, distinct detail
and avoid large flat areas. They are shown in **portrait 2:3** (1024×1536).

## Hard requirements (every image)

- **Portrait 2:3**, one single scene per image — no collage, no split panels.
- **Lots of fine detail** spread across the frame; **no large empty/solid zones**
  (big plain sky, water or wall) that would make featureless puzzle pieces.
- **No text, letters, numbers, captions, signatures, logos, watermarks, UI,
  frames or borders.**
- No real brands, no recognisable real people, no faces as the main subject
  requiring exact anatomy (prefer scenes/animals/places).
- Tasteful, calm, family-friendly.

## Diversity (this is the point of D-P1 — do NOT repeat the current look)

The existing 65 pictures are too similar: the same warm-orange "cozy sunset".
A batch must mix things up (the pipeline enforces and records this):

- **Styles** rotate across the batch: painterly, watercolour, realistic photo,
  vintage book illustration, stained glass / mosaic, Japanese woodblock, folk-art
  ornament. See `styles.yaml`.
- **Palettes** rotate: cold blue, green, pastel, night, snow-white, warm.
  **At most one third of a batch may be warm/orange.**
- **Golden hour / sunset / an overall yellow cast is forbidden by default** —
  only allowed if the theme explicitly calls for it.
- **Time of day & weather** vary: morning, day, night, fog, snow.
- **Viewpoints** vary: wide, close-up, top-down, interior-looking-out, underwater,
  low angle.

## Pilot styles (weight 0 — forced-run only for now)

Two author styles are being piloted. They are defined in `styles.yaml` with
`weight: 0` (they do **not** appear in a normal weighted batch yet) and
`own_palette: true` — a style with its own palette carries its palette **and**
light itself, and the batch builder never mixes in a rotation palette for it.

- **`classic_animation` — hand-drawn animation still.** Genuine hand-painted
  gouache/watercolour backgrounds, soft brushwork and paint texture, cinematic
  staging and depth, a romantic, mysterious, warm, fairy-tale mood. Faces are
  naturally pretty with normal-sized eyes (no caricature, no huge eyes). Deep
  noble palette (terracotta, warm brown, pine/olive/bottle green, autumn yellow
  and autumn blue) under warm golden-green light. **Never** 3D / CGI /
  photorealistic / typical digital-art or flat vector cel-shading. Do not name
  studios or characters.
- **`naive_poster` — modern author naive illustration, an expensive designer
  poster.** Hand-drawn, playful off proportions, wobbly outlines, flat
  contrasting colour fields, decorative pencil-grain texture; no shadows, no
  gradients, no 3D. For a jigsaw this must be **dense, not minimalist** — many
  small details, patterns and ornaments across the whole frame, no large plain
  zones. A **Christmas** variant is simply `naive_poster` + the `new_year` theme,
  not a separate style.

## Creative director (idea step)

Before generation, a text model brainstorms ~3–4× more ideas than pictures
needed and scores each 1–10 on **wow** ("want to assemble") and **puzzle**
("interesting to assemble" — many varied areas and details, no large plain
zones). The best, non-duplicate ideas go to generation. Favour: unusual
viewpoints (top-down, close-up), living moments (animals/people in action),
atmospheric places, a small easter egg (a hidden cat). Avoid: incompatible
splices (a village **and** underwater).

## Style & viewpoint rules

- **Style weights:** `photo` appears ~2× as often as the others; `painterly`,
  `watercolor`, `vintage_book`, `ukiyoe`, `folk` get the normal share.
- **Stained glass** uses *soft* contrast — muted glass tones and thin pale
  leading, **no harsh black outline**.
- **Underwater viewpoint is sea-only** — never spliced into land themes.
- **Default quality is `high`**; the medium/high compare mode is off by default.

## Composition tips for good puzzles

- Fill the frame edge-to-edge with texture (foliage, rooftops, waves, patterns).
- Favour mid-contrast, many colour transitions; avoid gradients that span a third
  of the frame.
- Keep a clear focal subject but surround it with incidental detail.

## Negative prompt (always appended)

> text, letters, words, numbers, caption, signature, watermark, logo, frame,
> border, collage, split screen, UI, interface, deformed hands, extra fingers,
> extra limbs, distorted faces, blurry, low detail, large empty areas, plain
> background, oversaturated yellow, sunset, golden hour

(Per-image, `sunset` / `golden hour` is only dropped from the negative list when
the theme or palette is explicitly warm.)
