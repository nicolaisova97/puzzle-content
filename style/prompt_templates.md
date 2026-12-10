# Prompt templates

`pipeline/prompts.py` assembles each prompt from these parts. One scene per image.

## Positive prompt

```
{subject}, {viewpoint}.
Style: {style.prompt}.
[Palette: {palette.prompt}. ]   # dropped for own_palette styles (S1–S8)
Lighting: {time.prompt}.
{BASE_EN} {PUZZLE_DIRECTIVE} Single scene, one picture, no collage.
```

- `BASE_EN` — the recipe v2 base block (see `style_guide.md`), prepended verbatim
  to every prompt.
- `{subject}` — from the creative director (or the calendar, `themes/calendar.yaml`),
  de-duplicated against the existing catalogue.
- `{style}` — rotated by weight from `style/styles.yaml`. S1–S8 are
  `own_palette: true`, so **no palette line** is added for them (the style owns
  its colour world). `{palette}` is rotated only into `vintage_book` / `folk`.
- `{time}` / `{viewpoint}` — rotated for variety.

## Negative prompt (always appended)

```
no text, no letters, no words, no logos, no brand names, no badges, no license
plate characters, no watermark, no signature, no existing copyrighted
characters, no celebrity likeness, no blood, no gore, no horror, no fog, no
haze, no mist, no blur, no bokeh, no depth-of-field blur, no large empty areas,
no plain background, no vignette darkness
```

…plus the puzzle-ability guards (collage, UI, deformed anatomy, smoke/steam,
bloom/glow/lens-flare, soft focus, whiteout, washed out, low contrast,
monochrome). Appended unless the style is own_palette or the palette is warm:

```
, oversaturated yellow, sunset, golden hour
```

## Style pilot

`python -m pipeline.run --styles cinematic_photo anime_scenic ...` renders **one
picture per style** (its `pilot_subject` / `pilot_theme` from `styles.yaml`),
skips the creative director and the warm cap, and is the way to review every
style once.

## Notes

- Keep subjects concrete and specific; avoid repeating a subject already in the
  catalogue (the pipeline checks tag/title overlap and skips near-duplicates).
- Providers that take a single prompt string receive `positive` with the negatives
  folded in as "avoid: …"; providers with a native negative field receive both.
