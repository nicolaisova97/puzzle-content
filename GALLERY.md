# Batch review

- Images: **7** accepted, **2** held in reserve (warm palette), 1 auto-rejected.
- Run cost: **$0.500** (cap $1.50), provider `openai`, model `gpt-image-2.6-sunburst`.
- Warm palettes: **3/7** (cap 33%) — ⚠️ too warm.
- Styles: {'photo': 2, 'ukiyoe': 2, 'vintage_book': 2, 'folk': 1}
- Palettes: {'cold_blue': 5, 'warm': 2} · Times: {'day': 4, 'night': 3}

## Reject from your phone

Comment on this PR with, e.g. `reject: id1, id2` to drop those pictures. **Merge = approve the rest.**

| preview | id (copy to reject) | title | style · palette · time | quality | AI | assemble | puzzle (sharp·flat·zones·twin·tone) | warmth |
|---|---|---|---|---|---|---|---|---|
| <img src="site/previews/winter_climbers_scale_01.webp" width="150"> | `winter_climbers_scale_01` | Ледяной маршрут / Frozen Ascent | photo · cold_blue · day | **high** | 9/10 | 8/10 | 309.6·0.0·8·0.438·0.523 | -0.181 |
| <img src="site/previews/new_year_neighbors_gather_01.webp" width="150"> | `new_year_neighbors_gather_01` | Звёздная площадь / Winter Star Square | photo · cold_blue · day | **high** | 8/10 | 8/10 | 431.5·0.021·8·0.104·0.329 | 0.018 |
| <img src="site/previews/new_year_fireworks_bloom_01.webp" width="150"> | `new_year_fireworks_bloom_01` | Зимний фейерверк / Winter Fireworks | ukiyoe · cold_blue · night | **high** | 9/10 | 9/10 | 641.0·0.0·8·0.188·0.453 | 0.198 |
| <img src="site/previews/new_year_clockmaker_appren_01.webp" width="150"> | `new_year_clockmaker_appren_01` | Часовщик перед полуноч / Clockmaker at Midnight | ukiyoe · cold_blue · night | **high** | 9/10 | 9/10 | 761.2·0.0·8·0.146·0.263 | 0.035 |
| <img src="site/previews/new_year_lantern_processio_01.webp" width="150"> | `new_year_lantern_processio_01` | Фонарный праздник / Lantern Procession | vintage_book · warm · day | **high** | 9/10 | 9/10 | 359.6·0.0·8·0.104·0.444 | 0.209 |
| <img src="site/previews/new_year_harbor_leads_01.webp" width="150"> | `new_year_harbor_leads_01` | Праздник в гавани / Harbor of Lights | folk · cold_blue · night | **high** | 9/10 | 9/10 | 643.9·0.0·8·0.0·0.309 | 0.031 |
| <img src="site/previews/winter_passenger_train_01.webp" width="150"> | `winter_passenger_train_01` | Снежная станция / Snowbound Station | vintage_book · warm · day | **high** | 9/10 | 9/10 | 392.7·0.0·8·0.062·0.523 | 0.201 |

## Auto-rejected (puzzle pre-check or vision judge)

- `new_year_families_skate_01` — score 8/10: судья отметил большие плоские зоны (лёд и небо) — `flaws.flat_zones`. Оставлено отклонённым, как ты просил.

## Резерв (тёплая палитра — НЕ публикуется; выбери отсюда вручную)

Оба кадра прошли судью (AI 9/10) и были хороши, но тёплые — срезаны только
diversity-бэкстопом, не по собираемости (twin/tone в норме). Перенесены в
`pool/reserve/` (`images/<id>.webp` + `previews/`), в каталог не попадают. Назови
id — верну в `site/` и опубликую.

| preview | id | тема | сюжет |
|---|---|---|---|
| <img src="pool/reserve/previews/new_year_brass_band_01.webp" width="150"> | `new_year_brass_band_01` | new_year | brass band at midnight in a snow-dusted station concourse, garlands, glass roof |
| <img src="pool/reserve/previews/winter_visitors_wander_01.webp" width="150"> | `winter_visitors_wander_01` | winter | visitors among citrus trees in a warmly lit conservatory on a snowy day |

## Creative director — 12/42 ideas chosen (`gpt-6-luna`)

| ✓ | idea | theme | wow | puzzle | note |
|---|---|---|---|---|---|
| ✅ | Ice climbers scale a frozen waterfall while a partner sorts ropes and carabiners on a ledge below. | winter | 9 | 9 | Icy ridges, climbing gear, and tiny figures create a dramatic maze of detail. |
| ✅ | Neighbors gather around a tall illuminated fir in a snowy town square decorated with handmade star lanterns. | new_year | 9 | 9 | The tree, lanterns, bundled crowds, and surrounding façades distribute detail across the scene. |
| ✅ | Fireworks bloom above a snowy river as rowers' boathouses and moored skiffs catch the colored reflections. | new_year | 10 | 8 | Reflections, boats, snow, and layered bursts make a striking scene without relying on empty sky. |
| ✅ | A clockmaker and apprentices gather around a newly repaired clock mechanism as midnight approaches. | new_year | 9 | 9 | Tiny gears, tools, hands, and brass components offer wonderfully precise puzzle detail. |
| ✅ | Families skate beneath strings of lanterns at a midnight rink bordered by food carts and bundled spectators. | new_year | 9 | 9 | Skate trails, lanterns, carts, and figures provide lots of small, connected details. |
| ✅ | A lantern procession winds through a snowy old quarter as musicians lead families toward a riverside celebration. | new_year | 9 | 9 | The winding procession links detailed costumes, lanterns, doorways, and street decorations. |
| ✅ | A brass band plays a midnight tune in a snow-dusted station concourse beneath garlands and a great glass roof. | new_year | 9 | 9 | Musicians, instruments, travelers, garlands, and roof framing provide abundant detail. |
| ✅ | A harbor tug leads a string of festoon-lit boats through a midnight celebration among docks and stacked lobster pots. | new_year | 9 | 9 | Boats, ropes, dock gear, lights, and water reflections give the harbor a dense visual rhythm. |
| ✅ | A red passenger train eases into a snowbound station where porters unload parcels beneath iron roof trusses. | winter | 8 | 9 | The train, roof structure, luggage, and passengers offer many distinct shapes. |
| ✅ | Visitors wander among citrus trees and fern-filled paths inside a warmly lit conservatory on a snowy day. | winter | 8 | 9 | Leafy plants, glass panes, visitors, and snow beyond create detail throughout. |
| ✅ | Astronomers adjust a brass telescope beneath the opened dome of a snow-dusted mountain observatory. | winter | 9 | 8 | Curved metal ribs, instruments, coats, and snowy glimpses make an unusual, detailed interior. |
| ✅ | A village ice-carving contest fills the square with sculptors shaping swans, bears, and curling vines. | winter | 8 | 9 | Each sculpture and tool station offers a different pattern without leaving the single scene. |
|  | A horse-drawn sleigh crosses a covered bridge where lanterns glow among snow-lined beams and wooden rails. | winter | 8 | 9 | Repeating beams frame the horses, lanterns, harness, and snowy approach. |
|  | A canal lockkeeper guides a narrow boat through a snowy lock lined with ropes, gates, and old mechanisms. | winter | 8 | 9 | Lock hardware and boat details create a satisfying arrangement of interlocking shapes. |
|  | Travelers in a warmly lit night train carriage share pastries and sparkling cider as snow slides past the windows. | new_year | 8 | 9 | Seat patterns, luggage, passengers, and window scenes create varied sections throughout. |
|  | A pastry team decorates tiny iced cakes and fruit tarts in a bakery window glowing on New Year's Eve. | new_year | 8 | 9 | Pastries, piping bags, tins, and shop details offer color and fine-grained variety. |
|  | Residents celebrate from a lively apartment courtyard filled with balcony plants, party dishes, and twinkling lights. | new_year | 8 | 9 | Balconies and courtyard tables create many little scenes while remaining one connected place. |
|  | A countryside barn dance gathers fiddlers, dancers, and a sleepy farm dog beneath strings of warm bulbs. | new_year | 8 | 9 | Dance patterns, barn beams, instruments, and farm decorations make every area interesting. |
|  | A ceramic studio hosts a New Year's gathering where guests paint small bowls among shelves of glazed pots and brushes. | new_year | 8 | 9 | Painted designs, tools, pottery shelves, and guests give the scene many satisfying pieces. |
|  | A narrow winter stream tumbles between snow-covered rocks as a fox drinks beneath icicle-fringed roots. | winter | 8 | 8 | The winding waterline and textured stones contrast beautifully with snow and fur. |
|  | A dog-sled team climbs a wooded pass while its musher checks a trail marker beside a drifted pine. | winter | 8 | 8 | Harnesses, dogs, trees, and trail gear make a strong sequence of small details. |
|  | Scientists in bright parkas service weather instruments at a remote snow-buried mountain station. | winter | 8 | 8 | Equipment, cables, clothing, and wind-sculpted snow give the scene intricate structure. |
|  | A family adds handmade ornaments to a fir tree in a snug parlor seen through an open doorway. | new_year | 8 | 8 | The doorway frames a busy room of ornaments, gifts, furniture, and family activity. |
|  | Friends toast the turning year on a rooftop terrace ringed with potted evergreens, blankets, and glowing windows. | new_year | 8 | 8 | People, terrace objects, rooflines, and window patterns keep the night scene full. |
|  | Neighbors fold dumplings together in a bustling kitchen before carrying steaming trays to the table. | new_year | 7 | 9 | Hands, dumplings, bowls, ingredients, and patterned cloth make an engaging tabletop puzzle. |
|  | A couple raises sparklers on a snowy footbridge while bundled neighbors cross beneath strings of paper lanterns. | new_year | 8 | 8 | Bridge ironwork, reflections, lanterns, and small figures make the composition richly layered. |
|  | A family of amateur astronomers celebrates midnight on a snowy hilltop beside telescopes, thermoses, and star charts. | new_year | 8 | 8 | The people and carefully arranged observing gear make the night setting detailed throughout. |
|  | A snowshoe hare threads between red-berried branches and tiny animal tracks in a dense winter thicket. | winter | 7 | 8 | Interlaced twigs, tracks, and fur make a lively pattern across the frame. |
|  | Skaters weave around a frozen pond while a bundled musician plays beside a ring of lanterns. | winter | 7 | 8 | Curving skate marks, reflections, and little groups create satisfying visual paths. |
|  | Ice fishers tend colorful little huts and tip-up flags on a frozen lake scattered with gear. | winter | 7 | 8 | Hut details and branching cracks break up the ice into many puzzle-friendly areas. |
|  | A chimney sweep balances on a snow-dusted roof as pigeons flutter around tiled chimneys and dormer windows. | winter | 7 | 8 | Roof tiles, chimney pots, birds, and clustered windows make every section distinctive. |
|  | A baker carries a tiered tray of warm rolls through a snowy lane as neighbors sweep their doorsteps. | winter | 7 | 8 | Shopfront details, baskets, bundled figures, and footprints reward close looking. |
|  | Cyclists wheel their decorated bicycles across an old stone bridge where snow gathers in the carved railings. | winter | 7 | 8 | Bicycle spokes, stonework, scarves, and snowy river edges make a finely varied composition. |
|  | A bundled laundromat worker shakes snow from a rug outside a colorful row of steaming washer windows. | winter | 7 | 8 | Window circles, laundry, snowbanks, and neighboring doors build a busy street scene. |
|  | A keeper feeds seals in a snowy harbor aquarium yard filled with nets, buckets, and frosted railings. | winter | 7 | 8 | Seals, rippling water, equipment, and icy railings provide varied shapes and surfaces. |
|  | A potter glazes small bowls beside a frost-patterned studio window crowded with tools and drying pots. | winter | 7 | 8 | Clay shapes, brushes, shelves, and window frost make the cozy interior richly textured. |
|  | A flock of waxwings feeds on frozen crabapples beside a cottage wall hung with skates and garden tools. | winter | 7 | 8 | Bird markings, berries, branches, and wall-hung objects form a dense tapestry. |
|  | A night gardener arranges winter branches, seed pods, and tiny lights into a celebratory doorway wreath. | new_year | 7 | 8 | Hands, natural materials, ribbons, and gardening tools create tactile close-up detail. |
|  | Gardeners prune a snow-covered apple orchard, stacking cut branches beside baskets of windfall fruit. | winter | 6 | 8 | Branch patterns, tools, baskets, and footprints fill the orchard with varied textures. |
|  | Sheep nose through fresh snow in a farmyard dotted with hay bales, buckets, and a weathered red barn. | winter | 6 | 8 | Animal coats and farm objects keep the snowy ground from feeling empty. |
|  | Chickadees, finches, and a red squirrel crowd a seed feeder tucked among snowy fir branches. | winter | 6 | 7 | Feathers, cones, seed, and layered boughs keep the small scene richly varied. |
|  | A red squirrel stashes pinecones in a hollow tree while nuthatches pick at seeds on the bark nearby. | winter | 6 | 7 | Bark grooves, cones, birds, and the squirrel's curled tail create compact detail. |
