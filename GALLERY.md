# Batch review

- Images: **3** accepted, **2** held in reserve (warm), 3 auto-rejected.
- Run cost: **$0.335** (cap $2.00), provider `openai`, model `gpt-image-2.6-sunburst`.
- Warm palettes: **1/3** (cap 33%) — ✅ balanced.
- Styles: {'anime_scenic': 1, 'ukiyo_poster': 1, 'detailed_cartoon': 1}
- Palettes: {'cold_blue': 2, 'warm': 1} · Times: {'day': 3}

## Reject from your phone

Comment on this PR with, e.g. `reject: id1, id2` to drop those pictures. **Merge = approve the rest.**

| preview | id (copy to reject) | title | style (asked→seen) · profile · time | quality | AI | assemble | max◆ | puzzle (sharp·flat·zones·twin·twin12×16·tone·dark) | warmth |
|---|---|---|---|---|---|---|---|---|---|
| <img src="site/previews/winter_asymmetric_hillside_01.webp" width="150"> | `winter_asymmetric_hillside_01` | Зимний город на склоне / Winter Hilltown | anime_scenic · diagonal · day | **high** | 9/10 | 9/10 | 500 | 444.6·0.0·8·0.188·0.068·0.508·0.004 | 0.002 |
| <img src="site/previews/winter_busy_midday_01.webp" width="150"> | `winter_busy_midday_01` | Зимний рынок / Winter Market | ukiyo_poster · architectural · day | **high** | 9/10 | 9/10 | 500 | 487.8·0.0·8·0.396·0.266·0.428·0.0 | 0.039 |
| <img src="site/previews/winter_intricate_fantastic_01.webp" width="150"> | `winter_intricate_fantastic_01` | Мастерская шестерён / Gearwright's Workshop | popart_comic→detailed_cartoon · top_down · day | **high** | 9/10 | 10/10 | 500 | 679.6·0.0·8·0.0·0.073·0.387·0.062 | 0.285 |

## Резерв (тёплая палитра — НЕ публикуется; выбери вручную)

Эти кадры прошли судью, но тёплые сверх лимита. Они в `pool/reserve/` и в каталог не попадают — назови id, чтобы опубликовать. (Категория «Еда» от лимита освобождена.)

| preview | id | категория | style · palette | puzzle (sharp·flat·zones·twin·tone) | warmth |
|---|---|---|---|---|---|
| <img src="pool/reserve/previews/winter_family_arctic_01.webp" width="150"> | `winter_family_arctic_01` | seasonal | vintage_book · cold_blue | 417.8·0.0·8·0.396·0.559 | 0.133 |
| <img src="pool/reserve/previews/winter_floor_dense_01.webp" width="150"> | `winter_floor_dense_01` | seasonal | vintage_book · green | 656.9·0.0·8·0.229·0.441 | 0.096 |

## Auto-rejected (puzzle pre-check or vision judge)

Saved in `pool/rejected/` (not published) so you can review them.

- <img src="pool/rejected/previews/winter_tabletop_crowded_01.webp" width="110"> `winter_tabletop_crowded_01` — score 9/10: Brightly colored toys and varied textures fill nearly the entire frame.; Clear object outlines and rich surface details make pieces engaging to sort.; The scene strongly matches the requested vintage-toy tabletop theme.; The visible outdoor view depicts spring rather than winter.
- <img src="pool/rejected/previews/winter_cluttered_clockmake_01.webp" width="110"> `winter_cluttered_clockmake_01` — score 9/10: Clocks, gears, tools, stonework, plants, and furnishings provide abundant detail across nearly the whole frame.; A small patch of sky is calmer than the densely illustrated workshop areas.; The fantasy castle setting extends beyond the requested workshop interior.
- <img src="pool/rejected/previews/winter_surreal_frozen_01.webp" width="110"> `winter_surreal_frozen_01` — score 9/10: Crystal formations, mountain ridges, icy cliffs, and reflective water provide rich detail throughout.; Floating ice islands closely match the surreal frozen-valley theme.; A few stretches of smooth sky are less distinctive; tropical-looking palms are an odd note in the winter scene.

## Creative director — 8/8 ideas chosen (`gpt-6-luna`)

| ✓ | idea | theme | world | palette family | profile | wow | puzzle |
|---|---|---|---|---|---|---|---|
| ✅ | an asymmetric hillside old town of mismatched leaning houses, crooked staircases and little bridges at different heights under cold clear winter light, each side of the view different | winter | architecture | cold blue grey | diagonal | 8 | 8 |
| ✅ | the floor of a dense snow-dusted pine and birch forest with ferns, mossy rocks, roots and fallen logs, no rivers lakes or sea | winter | nature | green monochrome | environmental | 8 | 8 |
| ✅ | a tabletop crowded with brightly coloured vintage toys — spinning tops, marbles, tin robots, wooden blocks and paper boats | winter | objects | turquoise and coral | object_collection | 8 | 8 |
| ✅ | a family of arctic foxes and a snowy owl among frosted rocks, tundra grass and low shrubs in the cold daylight | winter | animals | contrasting pastel | close_up | 8 | 8 |
| ✅ | a busy midday winter city square with market stalls, a tram, shop fronts and crowds of people in winter coats under a clear bright sky, full daylight | winter | architecture | sand terracotta ochre | architectural | 8 | 8 |
| ✅ | a cluttered clockmaker's workshop interior packed with tools, brass gears, glass jars, drawings and dozens of clocks on crowded shelves | winter | interior | earthy | isometric | 8 | 8 |
| ✅ | a surreal frozen valley of giant translucent crystal formations and floating islands of ice, no buildings or structures anywhere | winter | fantasy_landscape | violet and yellow | panoramic | 8 | 8 |
| ✅ | an intricate fantastical brass-and-copper machine of interlocking gears, pipes, pistons and dials, seen in detail | winter | mechanics | red and black | top_down | 8 | 8 |
