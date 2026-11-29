# Prompt templates

`pipeline/prompts.py` assembles each prompt from these parts. One scene per image.

## Positive prompt

```
{subject}, {viewpoint}.
Style: {style.prompt}.
Palette: {palette.prompt}. Lighting: {time.prompt}.
Rich fine detail across the whole frame, many small elements, no large empty
areas. Portrait 2:3 composition. Single scene.
```

- `{subject}` — from the theme (`themes/calendar.yaml`), reworded for variety and
  de-duplicated against the existing catalogue (`catalog/existing_catalog.json`).
- `{style}` / `{palette}` / `{time}` / `{viewpoint}` — rotated from
  `style/styles.yaml` so a batch is diverse (≤ 1/3 warm palettes).

## Negative prompt (always)

```
text, letters, words, numbers, caption, signature, watermark, logo, frame,
border, collage, split screen, UI, deformed hands, extra fingers, extra limbs,
distorted faces, blurry, low detail, large empty areas, plain background
```

Appended unless the chosen palette is warm:

```
, oversaturated yellow, sunset, golden hour
```

## Notes

- Keep subjects concrete and specific; avoid repeating a subject already in the
  catalogue (the pipeline checks tag/title overlap and skips near-duplicates).
- Providers that take a single prompt string receive `positive` with the negatives
  folded in as "avoid: …"; providers with a native negative field receive both.
