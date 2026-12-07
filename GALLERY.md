# Batch review

- Images: **4** accepted, 2 auto-rejected.
- Run cost: **$0.333** (cap $1.00), provider `openai`, model `gpt-image-2.6-sunburst`.
- Warm palettes: **2/4** (cap 33%) — ⚠️ too warm.
- Styles: {'painterly': 1, 'folk': 2, 'vintage_book': 1}
- Palettes: {'warm': 2, 'cold_blue': 2} · Times: {'day': 3, 'night': 1}

## Reject from your phone

Comment on this PR with, e.g. `reject: id1, id2` to drop those pictures. **Merge = approve the rest.**

| preview | id (copy to reject) | title | style · palette · time | quality | AI | assemble | puzzle (sharp·flat·zones·twin·tone) | warmth |
|---|---|---|---|---|---|---|---|---|
| <img src="site/previews/new_year_clockmakers_works_01.webp" width="150"> | `new_year_clockmakers_works_01` | Новогодний часовой дво / Clockwork New Year | painterly · warm · day | **high** | 9/10 | 9/10 | 193.1·0.0·8·0.521·0.453 | 0.251 |
| <img src="site/previews/new_year_neighbors_gather_02.webp" width="150"> | `new_year_neighbors_gather_02` | Ёлка на площади / Town Square Tree | naive_poster · warm · night | **high** | 9/10 | 9/10 | 745.7·0.0·8·0.0·0.277 | 0.1 |
| <img src="site/previews/new_year_canal_side_01.webp" width="150"> | `new_year_canal_side_01` | Канал в полночь / Midnight Canal | folk · cold_blue · night | **high** | 9/10 | 9/10 | 748.8·0.0·8·0.0·0.31 | 0.026 |
| <img src="site/previews/winter_snowbound_railway_01.webp" width="150"> | `winter_snowbound_railway_01` | Зимний поезд / Winter Platform | vintage_book · cold_blue · day | **high** | 9/10 | 9/10 | 892.3·0.0·8·0.0·0.404 | 0.08 |

## Auto-rejected (puzzle pre-check or vision judge)

- `new_year_midnight_lantern_01` — score 8/10: Rich detail and color variation across most of the frame make it engaging to assemble.; The lantern procession, decorated village, and snowy hillside closely match the requested scene.; Some dark sky and snow areas have less distinctive piece cues than the rest.
- `new_year_coastal_lighthous_01` — score None/10: puzzle pre-check: pieces look alike (83% of cells have a near-twin > 78%)

## Creative director — 6/21 ideas chosen (`gpt-6-luna`)

| ✓ | idea | theme | wow | puzzle | note |
|---|---|---|---|---|---|
| ✅ | A clockmaker’s workshop celebrates the new year as apprentices turn a giant clock mechanism, surrounded by brass gears, tiny clocks, ribbons, and confetti. | new_year | 9 | 10 | Layered gears and many little objects create intricate, tactile piece shapes, while the clock gives the celebration a clear focus. |
| ✅ | Neighbors gather around a towering, lantern-wrapped fir in a snowy town square as musicians play and children skate around its base. | new_year | 9 | 9 | The decorated tree anchors a busy circle of skaters, stalls, garlands, and bundled figures instead of leaving empty night sky. |
| ✅ | A midnight lantern procession winds through a snow-covered hillside village, with neighbors carrying glowing handmade lanterns past decorated doorways. | new_year | 9 | 9 | The glowing procession forms a vivid path among detailed roofs, footprints, windows, and winter decorations. |
| ✅ | A canal-side skating party marks midnight with musicians on a little bridge, bundled skaters, decorated ice lanterns, and reflections among the moored boats. | new_year | 9 | 9 | Boats, skaters, bridgework, and patterned reflections make the ice feel detailed rather than like a plain open surface. |
| ✅ | A coastal lighthouse keeper and neighbors watch midnight fireworks from a crowded lantern-lit stairway, with tide pools, wet rocks, and seabirds below. | new_year | 9 | 9 | The fireworks are balanced by richly detailed steps, rocks, tide pools, and figures throughout the vertical composition. |
| ✅ | A snowbound railway platform bustles as a little steam train arrives, with bundled travelers, lanterns, parcels, and snow-dusted luggage filling the scene. | winter | 8 | 9 | Repeating rails and roof beams contrast with tiny varied travelers, while steam and snow add satisfying soft-edged pieces. |
|  | Snowshoers cross a narrow wooden bridge over a frozen ravine, where icicles, exposed rocks, and evergreen boughs crowd the banks. | winter | 8 | 9 | The bridge creates a clear route through intricate rock, ice, boot-print, and evergreen patterns. |
|  | A winter harbor crew unloads baskets of fish from a small blue boat as snow gathers on ropes, nets, crates, and mooring posts. | winter | 8 | 9 | Knotted rigging and stacked crates offer crisp puzzle shapes, with busy figures and fish adding playful detail. |
|  | A village blacksmith repairs sled runners in an open-front workshop while neighbors warm their hands near the forge and snow piles around the doorway. | winter | 8 | 9 | Glowing tools, brickwork, winter clothing, and snow make a richly textured scene with warm-cool contrast. |
|  | A pair of otters slides across a narrow frozen stream between snow-covered reeds, scattered alder cones, and paw-printed banks. | winter | 8 | 9 | The winding waterway organizes a dense patchwork of ice, reeds, tracks, and expressive animal poses. |
|  | A mountain rescue team guides a stranded sheep through a rocky snow pass, with packs, trail markers, windblown grasses, and tiny alpine flowers visible. | winter | 8 | 9 | Distinctive gear and rock shapes make rewarding clusters, while the sheep and rescuers give the scene a lively focal point. |
|  | A family raises sparkling glasses at midnight in a crowded conservatory party, with paper stars, potted palms, candles, and fireworks reflected in the glass. | new_year | 8 | 9 | Reflections, party details, foliage, and tiny bursts of light provide abundant variation across the frame. |
|  | A rooftop gathering welcomes the new year as friends release small paper lanterns above closely packed chimneys, potted herbs, and strings of lights. | new_year | 8 | 9 | The lanterns add sparkle, while rooftops, partygoers, pots, and lights fill the entire composition with varied shapes. |
|  | A train dining car hosts a lively new-year toast as the midnight countryside flashes past, with tiny window reflections, table settings, and garlands. | new_year | 8 | 9 | Repeating windows and tables give structure, while passengers, glassware, and passing lights reward close inspection. |
|  | A village fire brigade rings in the new year with a friendly brass-band parade, hand-pulled fire cart, woolly hats, and confetti on a cobbled square. | new_year | 8 | 9 | Uniform details, brass instruments, cobbles, and scattered confetti offer a cheerful abundance of small puzzle-worthy shapes. |
|  | A family of bakers prepares winter pastries in a snug shop, surrounded by sugared treats, floury tools, garlands, and fogged windowpanes. | winter | 7 | 9 | Shelves, pastries, and warm reflections provide a dense mosaic of colors and shapes without a blank wall. |
|  | A flock of waxwings feasts on bright berries in a snow-dusted rowan tree, with frosted seed heads and curled leaves filling the foreground. | winter | 8 | 8 | Bird markings, berry clusters, and crossing twigs create satisfying small-scale variety across the frame. |
|  | A frost-covered conservatory is tended by a gardener watering winter citrus trees, with tiled paths, pots, tools, and leaves crowding the glasshouse. | winter | 7 | 9 | Dense foliage, panes, pots, and patterned tiles keep every region interesting, with frost sparkling at the edges. |
|  | A neighborhood courtyard hosts a new-year potluck beneath strings of tiny lights, with steaming dishes, folding chairs, potted trees, and children playing. | new_year | 7 | 9 | Many small food, decoration, and people details create a welcoming scene that is fun to explore piece by piece. |
|  | A red squirrel darts between snow-laden apple branches, gathering fallen fruit as tiny birds peck at seeds below. | winter | 7 | 8 | Interlocking branches, bright apples, animal faces, and patterned snow keep detail lively throughout. |
|  | A fox curls beneath a root-covered stone wall while a nearby post carrier leaves a trail of footprints through a richly tangled snowy lane. | winter | 7 | 8 | The winding footprints lead the eye among roots, stones, parcels, and snow textures; the fox makes a charming discovery. |
