# Prompt templates

`pipeline/prompts.py` assembles each prompt from these parts. One scene per image.

## Positive prompt (recipe v3)

```
{subject}, {viewpoint}.
Style: {style.prompt}.
[Palette: {palette.prompt}. ]        # dropped for own_palette styles (S1–S8)
Composition: {composition_profile}.  # one of the 10 profiles, chosen by subject
Lighting: {lighting}.                # director's lighting, else rotated time
{BASE_EN} {PUZZLE_DIRECTIVE}[ {VEHICLE_DIRECTIVE}] Single scene, one picture, no collage.
```

- `BASE_EN` / `PUZZLE_DIRECTIVE` — the recipe v3 neutral base block + jigsaw
  requirements (see `style_guide.md`), in every prompt.
- `{composition_profile}` — one of the 10 profiles (panoramic, architectural,
  symmetrical, diagonal, top_down, close_up, isometric, environmental,
  character_scene, object_collection), chosen by the creative director per
  subject (fallback: rotation). A profile appears ≤ 2× per batch.
- `{subject}` / `{viewpoint}` / `{lighting}` — from the creative director (or the
  calendar + rotation), de-duplicated against the existing catalogue.
- `{style}` — rotated by weight from `style/styles.yaml`. S1–S8 are
  `own_palette: true`, so **no palette line**. `{palette}` rotates only into
  `vintage_book` / `folk`.
- `VEHICLE_DIRECTIVE` — appended only when the subject names a vehicle, forcing a
  fully original fictional silhouette (recipe v3 §6).

## Negative prompt (recipe v3, always appended)

Bans text/logos/IP/real vehicles/gore/anatomy, **plus the repetition of v2's
composition clichés** (corner framing, auto birds/petals/particles, unnecessary
sun/moon discs, repeated lanterns, decorative clutter, generic fantasy wallpaper
composition). It forbids *automatic repetition* of those motifs, not the motifs
themselves — a scene may still use a branch or a sun when it genuinely calls for
one. See `NEGATIVE_BASE` in `pipeline/prompts.py` for the exact string.

Appended unless the style is own_palette or the palette is warm: `oversaturated
yellow`.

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
