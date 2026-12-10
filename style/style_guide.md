# SnapPuzzle — image style guide (recipe v3, 2026-12-10)

Pictures are **jigsaw puzzles**, so they must be rich in distinct detail and
avoid large featureless areas. They are shown in **portrait 2:3** (1024×1536).

**v3 shifts the goal from maximum decorative density to maximum variety.** v2
made every style follow one composition formula (central subject + foreground
frame + background landmark + filled sky + big sun/reflections), so only the
art technique changed while the visual signature stayed the same. v3 removes
those mandatory templates: the **subject and a chosen composition profile**
decide the layout, and detail can come from architecture, overhead object
arrangements, organic textures or city life — not only from piling on objects.

## Hard requirements (every image)

- **Portrait 2:3**, one single scene — no collage, no split panels.
- **Detailed and enjoyable to assemble**, with varied density: large shapes,
  medium structures and small details. Calm regions are allowed if they still
  carry texture, tonal variation or structure. **No large featureless areas.**
- **No text, letters, numbers, logos, brand names, badges, watermarks.**
- **No existing copyrighted characters** or celebrity likeness — original
  characters only. **Vehicles are entirely original fictional designs** (never a
  real class/era cue like "Japanese sports coupe", "1990s", "retro supercar");
  at most **~1 vehicle per 10 pictures**. Public-domain **mythology is allowed**.
- **No blood, gore or horror.** Tasteful, family-friendly.

## Composition diversity (the core of v3)

Do **not** use a fixed composition template. Foreground framing, decorative
borders and background landmarks are **optional, never mandatory**; don't put
branches/arches/gates/columns in the corners by reflex. Open sky/water/walls are
fine — keep them interesting with texture and light, not clutter. Big sun/moon
discs, wet reflections and dramatic sunsets are **optional**, not signatures;
vary lighting (diffused, overcast, interior, side, candlelight, window, midday).

### 10 composition profiles

The creative director assigns one per picture **by subject** (not by rotation),
and a profile appears **at most twice per batch**:

`panoramic` · `architectural` · `symmetrical` · `diagonal` · `top_down` ·
`close_up` · `isometric` · `environmental` · `character_scene` ·
`object_collection`

Reference techniques (inspiration, don't copy): a house in isometric cut-away; a
workshop seen from directly overhead; a coral reef filling the frame with no sky;
a crowded medieval market.

## Base block (prepended to every positive prompt)

> Vertical 2:3 composition. Create a visually rich, carefully composed
> illustration with a distinctive visual identity. Choose the focal arrangement,
> perspective, spatial layout and distribution of detail according to the
> subject. Use a combination of large recognizable forms, medium-sized
> structural elements and numerous small distinguishable details. Maintain clear
> visual separation between important objects. Use varied textures, materials,
> surface patterns and environmental details throughout the image. Create
> natural depth … Use a deliberate color palette suited to the scene. Preserve
> strong local contrast … The composition must feel intentional and unique, not
> generated from a reusable decorative template.

## Puzzle directive (appended to every prompt)

> JIGSAW PUZZLE REQUIREMENTS: … Maintain visual information across the entire
> canvas, but **vary the density and scale of detail naturally**. … Avoid large
> featureless regions and repetitive visual patterns. **Do not fill every
> available space with decorative objects**; some regions may be calmer if they
> carry texture/tone/structure. … Avoid repeating the same small decorative
> elements throughout the composition.

## Negative (appended to every prompt)

Bans text/logos/IP/real vehicles/gore/anatomy **and the v2 clichés' repetition**:
`no repetitive composition templates, no mandatory corner framing, no decorative
branches in every corner, no automatically added birds, petals or floating
particles, no unnecessary sun or moon discs, no repeated lantern decorations, no
excessive decorative clutter, no generic fantasy wallpaper composition`. It
forbids *automatic repetition* of those motifs, not the motifs themselves.

## Seasonal adaptation

A season is an **environment**, not a decoration set. Winter is not automatically
snow + lanterns + berries — it can be a dry frozen landscape, a frost-covered
city, an icy coast, an indoor winter scene or a clear cold mountain. In a winter
batch, **snow is at most half** the pictures. Lighting is decoupled from weather.

## Styles (recipe v3)

All of S1–S8 are **`own_palette: true`** (no palette rotation mixed in). The v3
prompts keep the detail but drop each style's cliché (mandatory sunset, blue sky
+ petals, hidden-object fill, red sun disc, gold+turquoise only, palms + wet
street, etc.) and invite the model to vary subject, palette and composition.

| key | weight | v3 change |
|---|---|---|
| `cinematic_photo` | ×3 | vary time/weather; no default golden hour or wet reflections |
| `anime_scenic` | ×3 | petals & blue sky optional |
| `detailed_cartoon` | ×2 | keep density but don't fill every corner; vary scene types |
| `ukiyo_poster` | ×2 | red sun disc optional; vary palette & subject |
| `epic_fantasy_paint` | ×1 | vary materials/architecture/effects |
| `synthwave_retro` | ×1 | palms/sunset/wet street optional |
| `popart_comic` | ×1 | vary comic treatment & layout |
| `layered_vector` | ×1 | allow city/architecture/sea/object subjects |
| `cyberpunk_neon` | ×2 | **v3.1 S9** — future city, neon, holographic symbols (no text), multi-level streets, rain not fog |
| `vintage_book`, `folk` | ×1 | retained; rotating palette |

Retired (weight 0, kept only for QC back-classification): `painterly`,
`watercolor`, `stained_glass`.

## Batch diversity (creative director)

The director tags each idea with `composition_profile`, `viewpoint`, `lighting`,
`weather`, `dominant_colors`, `motifs`, `world`, `palette_family`, and the
selection enforces: each profile ≤ 2, snow ≤ half (winter), repeated motifs
capped — so a batch is a *varied collection*, not eight variations of one look.
(No image embeddings yet.)

**v3.1 batch balance.** The director draws on year-round **theme pools**
(`themes/calendar.yaml` → `pools`: Japan, vehicles, nature-without-people,
wildlife, cyberpunk, cosy interiors, seascapes, fantasy realms) alongside the
current season, and the selection targets **~1/3 seasonal + ~2/3 year-round**.
World caps: architecture ≤ ~3/8, water/reflections ≤ ~2/8. Palette caps: a
blue+amber contrast ≤ 2, a red accent not in every picture, one palette family
≤ ~3/8. Vehicles ≤ ~2/12 (original fictional designs only). The red-berries /
camellia / hidden-cat clichés appear at most once per batch. Object, interior
and mechanism scenes are routed to a **year-round** theme so the season judge
does not gate them.

## Checks (unchanged — kept as a safety net)

- Local `puzzle_check.py`: sharpness, flat-fraction, colour zones, twin-fraction,
  dominant-tone, dark-fraction (dark is a flag, not a reject).
- Vision judge `quality_check.py`: rejects text/logos, IP / real car marque
  (`flaws.ip`), gore, collage, bad anatomy, big flat zones, off-season scenes.
- **Default quality is `high`.**
