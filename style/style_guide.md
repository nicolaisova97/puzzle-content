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
