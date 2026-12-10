# Batch review

- Images: **7** accepted, **3** held in reserve (warm), 2 auto-rejected.
- Run cost: **$0.501** (cap $2.00), provider `openai`, model `gpt-image-2.6-sunburst`.
- Warm palettes: **3/7** (cap 33%) — ⚠️ too warm.
- Styles: {'vintage_book': 2, 'epic_fantasy_paint': 1, 'ukiyo_poster': 1, 'cinematic_photo': 1, 'cyberpunk_neon': 1, 'detailed_cartoon': 1}
- Palettes: {'warm': 4, 'cold_blue': 3} · Times: {'night': 3, 'day': 4}

## Reject from your phone

Comment on this PR with, e.g. `reject: id1, id2` to drop those pictures. **Merge = approve the rest.**

| preview | id (copy to reject) | title | style (asked→seen) · profile · time | quality | AI | assemble | max◆ | puzzle (sharp·flat·zones·twin·twin12×16·tone·dark) | warmth |
|---|---|---|---|---|---|---|---|---|---|
| <img src="site/previews/pets_plump_tabby_01.webp" width="150"> | `pets_plump_tabby_01` | Кот у окна / Window Cat | watercolor→vintage_book · symmetrical · night | **high** | 9/10 | 9/10 | 500 | 562.0·0.0·8·0.146·0.109·0.551·0.019 | 0.326 |
| <img src="site/previews/myths_great_coiling_01.webp" width="150"> | `myths_great_coiling_01` | Дракон снежных гор / Dragon of Snowy Peaks | epic_fantasy_paint · diagonal · day | **high** | 9/10 | 9/10 | 280 | 388.4·0.0·8·0.521·0.188·0.545·0.004 | -0.05 |
| <img src="site/previews/japan_bustling_japanese_01.webp" width="150"> | `japan_bustling_japanese_01` | Осенний рынок / Maple Market Lane | ukiyo_poster · top_down · day | **high** | 9/10 | 9/10 | 280 | 315.8·0.0·8·0.417·0.411·0.531·0.002 | 0.244 |
| <img src="site/previews/space_vast_ringed_01.webp" width="150"> | `space_vast_ringed_01` | Мир под кольцами / Rings Over Craters | cinematic_photo · close_up · night | **high** | 9/10 | 9/10 | 96 | 334.9·0.0·8·0.583·0.812·0.61·0.055 | 0.033 |
| <img src="site/previews/future_rain_soaked_01.webp" width="150"> | `future_rain_soaked_01` | Неон под дождём / Neon Rain City | cyberpunk_neon · character_scene · day | **high** | 9/10 | 9/10 | 500 | 456.8·0.0·8·0.104·0.193·0.261·0.108 | 0.018 |
| <img src="site/previews/workshops_cluttered_invent_01.webp" width="150"> | `workshops_cluttered_invent_01` | Часовая мастерская / Inventor's Workshop | vintage_book · panoramic · night | **high** | 9/10 | 9/10 | 500 | 365.4·0.0·8·0.271·0.365·0.287·0.031 | -0.047 |
| <img src="site/previews/cozy_snug_winter_01.webp" width="150"> | `cozy_snug_winter_01` | Зимний уголок / Winter Reading Nook | detailed_cartoon · architectural · day | **high** | 10/10 | 10/10 | 500 | 508.1·0.0·8·0.146·0.172·0.466·0.027 | 0.2 |

## Резерв (тёплая палитра — НЕ публикуется; выбери вручную)

Эти кадры прошли судью, но тёплые сверх лимита. Они в `pool/reserve/` и в каталог не попадают — назови id, чтобы опубликовать. (Категория «Еда» от лимита освобождена.)

| preview | id | категория | style · palette | puzzle (sharp·flat·zones·twin·tone) | warmth |
|---|---|---|---|---|---|
| <img src="pool/reserve/previews/wildlife_crowded_tropical_01.webp" width="150"> | `wildlife_crowded_tropical_01` | animals | detailed_cartoon · green | 485.5·0.0·8·0.0·0.263 | 0.156 |
| <img src="pool/reserve/previews/transport_invented_ornate_01.webp" width="150"> | `transport_invented_ornate_01` | transport | vintage_book · green | 477.5·0.0·8·0.0·0.324 | 0.138 |
| <img src="pool/reserve/previews/art_original_impressionist_01.webp" width="150"> | `art_original_impressionist_01` | art | vintage_book · cold_blue | 294.8·0.0·8·0.583·0.643 | 0.085 |

## Auto-rejected (puzzle pre-check or vision judge)

Saved in `pool/rejected/` (not published) so you can review them.

- <img src="pool/rejected/previews/transport_completely_origi_01.webp" width="110"> `transport_completely_origi_01` — score 8/10: Dense architectural, vehicle, crowd, stall, and reflection details span most of the frame.; The broad sky has some comparatively calm blue areas, but scattered clouds and color gradients add variation.; A small building sign appears to read HOTEL.
- <img src="pool/rejected/previews/travel_washed_mediterranea_01.webp" width="110"> `travel_washed_mediterranea_01` — score 6/10: Rich architectural, floral, stone, and water detail covers most of the frame.; The many abruptly joined scenes create a noticeable patchwork collage.; The moonlit night setting differs from the requested sun-washed scene.

## Creative director — 12/12 ideas chosen (`gpt-6-luna`)

| ✓ | idea | theme | world | palette family | profile | wow | puzzle |
|---|---|---|---|---|---|---|---|
| ✅ | a completely original fictional sports car of invented design on a rain-slick neon harbour road at dusk, reflections, crowds and stalls | transport | vehicle |  |  | 8 | 8 |
| ✅ | an invented ornate airship with a brass-and-glass gondola moored above a crowded terraced hill town, rigging, flags and rooftops | transport | vehicle |  |  | 8 | 8 |
| ✅ | a plump tabby cat asleep among potted herbs, teacups and books on a sunlit cluttered windowsill above a busy street | pets | interior |  |  | 8 | 8 |
| ✅ | a great coiling eastern dragon of original design winding over a misty mountain gorge, fine scales, swirling clouds and tiny temples below | myths | fantasy |  |  | 8 | 8 |
| ✅ | a bustling old Japanese market street of food stalls, hanging paper lanterns and noren curtains beneath maples, many small wares | japan | architecture |  |  | 8 | 8 |
| ✅ | a vast ringed gas giant and its moons above a detailed rocky crater field with a tiny expedition rover, instruments and a dense starfield | space | space |  |  | 8 | 8 |
| ✅ | a sun-washed Mediterranean cliffside town of stacked pastel houses, stone stairs, laundry lines and flower pots, invented, no signage | travel | architecture |  |  | 8 | 8 |
| ✅ | an original impressionist flower garden with a parasol figure on a path, loose dappled broken brushwork, a new scene not a copied painting | art | nature |  |  | 8 | 8 |
| ✅ | a rain-soaked multi-level neon future city street with holographic symbols and no readable text, skybridges, drones and crowds | future | architecture |  |  | 8 | 8 |
| ✅ | a crowded tropical aviary ledge of parrots, toucans, finches and lizards among dripping jungle leaves beside a waterfall | wildlife | nature |  |  | 8 | 8 |
| ✅ | a cluttered inventor's workshop packed with brass contraptions, gears, hand tools, jars, blueprints and hanging lamps | workshops | interior |  |  | 8 | 8 |
| ✅ | a snug winter reading nook stuffed with books, quilts, a sleeping cat, lamps, mugs and a frost-edged window | cozy | interior |  |  | 8 | 8 |
