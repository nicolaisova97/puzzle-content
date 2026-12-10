# Batch review

- Images: **5** accepted, **1** held in reserve (warm), 2 auto-rejected.
- Run cost: **$0.334** (cap $2.00), provider `openai`, model `gpt-image-2.6-sunburst`.
- Warm palettes: **2/5** (cap 33%) — ⚠️ too warm.
- Styles: {'ukiyo_poster': 1, 'epic_fantasy_paint': 2, 'popart_comic': 1, 'detailed_cartoon': 1}
- Palettes: {'cold_blue': 3, 'warm': 2} · Times: {'day': 2, 'night': 1, 'evening': 1, 'morning': 1}

## Reject from your phone

Comment on this PR with, e.g. `reject: id1, id2` to drop those pictures. **Merge = approve the rest.**

| preview | id (copy to reject) | title | style (asked→seen) · profile · time | quality | AI | assemble | puzzle (sharp·flat·zones·twin·tone·dark) | warmth |
|---|---|---|---|---|---|---|---|---|
| <img src="site/previews/winter_frozen_waterfall_01.webp" width="150"> | `winter_frozen_waterfall_01` | Ледяное ущелье / Frozen Gorge | ukiyo_poster · environmental · day | **high** | 8/10 | 8/10 | 334.1·0.0·8·0.292·0.63·0.003 | 0.06 |
| <img src="site/previews/new_year_sweeping_papier_01.webp" width="150"> | `new_year_sweeping_papier_01` | Парад дракона / Dragon Parade | epic_fantasy_paint · diagonal · night | **high** | 9/10 | 9/10 | 277.9·0.0·8·0.375·0.619·0.031 | 0.24 |
| <img src="site/previews/winter_perfectly_ordered_01.webp" width="150"> | `winter_perfectly_ordered_01` | Ледяной дворец / Palace of Ice | popart_comic · symmetrical · day | **high** | 9/10 | 9/10 | 803.5·0.0·8·0.042·0.336·0.025 | -0.096 |
| <img src="site/previews/new_year_stone_bell_01.webp" width="150"> | `new_year_stone_bell_01` | Звон над снегом / Bell Over Snow | layered_vector→epic_fantasy_paint · architectural · evening | **high** | 9/10 | 9/10 | 211.4·0.0·8·0.375·0.495·0.111 | 0.182 |
| <img src="site/previews/new_year_mountain_observat_01.webp" width="150"> | `new_year_mountain_observat_01` | Рассвет в обсерватории / Dawn Observatory | folk→detailed_cartoon · architectural · morning | **high** | 9/10 | 9/10 | 402.8·0.021·8·0.25·0.329·0.007 | -0.127 |

## Резерв (тёплая палитра — НЕ публикуется; выбери вручную)

Эти кадры прошли судью, но тёплые сверх лимита. Они в `pool/reserve/` и в каталог не попадают — назови id, чтобы опубликовать. (Категория «Еда» от лимита освобождена.)

| preview | id | категория | style · palette | puzzle (sharp·flat·zones·twin·tone) | warmth |
|---|---|---|---|---|---|
| <img src="pool/reserve/previews/new_year_cutaway_view_01.webp" width="150"> | `new_year_cutaway_view_01` | seasonal | synthwave_retro · night | 333.5·0.0·8·0.104·0.244 | 0.088 |

## Auto-rejected (puzzle pre-check or vision judge)

Saved in `pool/rejected/` (not published) so you can review them.

- <img src="pool/rejected/previews/new_year_winding_riverfron_01.webp" width="110"> `new_year_winding_riverfron_01` — score 9/10: Rich, varied detail spans the whole frame: people, architecture, foliage, fireworks, and candlelit water.; The water has enough ripples and reflections to remain engaging despite occupying a large area.; Families watching fireworks and floating candle cups closely match the requested scene.; Golden foliage and warm clothing suggest autumn rather than the expected winter new-year setting.
- <img src="pool/rejected/previews/new_year_year_fireworks_01.webp" width="110"> `new_year_year_fireworks_01` — score 9/10: Fireworks, mountain ridges, settlement lights, textured cliffs, foliage, and river reflections provide detail throughout.; The river and patches of night sky are darker, but reflections and fireworks keep them visually varied.; The gorge and fireworks fit the requested subject, though the foliage depicts autumn rather than winter.

## Creative director — 8/30 ideas chosen (`gpt-6-luna`)

| ✓ | idea | theme | wow | puzzle | note |
|---|---|---|---|---|---|
| ✅ | A frozen waterfall descends through a deep basalt gorge, its layered ice catching the light above a narrow stream. | winter | 9 | 9 | Contrasting rock strata and translucent ice create varied textures across the full image. |
| ✅ | A sweeping papier-mâché dragon carried by costumed performers winds through a crowded city avenue for a new-year celebration. | new_year | 9 | 9 | The dragon's long curve and dense costume details create a dramatic, intricately connected image. |
| ✅ | A cutaway view reveals several neighbors preparing for the new year in separate rooms of a narrow snowbound apartment building. | new_year | 8 | 10 | Distinct rooms form natural puzzle zones, each with its own small story and objects. |
|  | An elevated old-city courtyard hosts an intimate new-year dance, its patterned floor radiating around the musicians. | new_year | 8 | 10 | The patterned floor and distributed figures give the scene strong structure and abundant small details. |
|  | An isometric hillside hamlet steps down toward a frozen stream, with smoke rising from a few stone chimneys. | winter | 8 | 9 | The stepped roofs and varied house shapes make a dense, readable puzzle with many small landmarks. |
| ✅ | A perfectly ordered courtyard of ice sculptures surrounds a still reflecting pool in a northern palace garden. | winter | 8 | 9 | Balanced structure gives the eye a clear route while each sculpture and reflection adds detail. |
|  | Warm mineral water steams inside a stone bathhouse courtyard while frost gathers on its tiled roof and garden rocks. | winter | 8 | 9 | Steam, stone, tile, and water create a layered scene full of distinct puzzle textures. |
| ✅ | An old stone bell tower opens onto its timber frame as a great bronze bell is prepared to ring in the new year. | new_year | 8 | 9 | The tower's beams, masonry, and bell provide bold shapes and fine structural detail. |
| ✅ | A winding riverfront promenade glows with floating candle cups as families watch the first new-year lights across the water. | new_year | 8 | 9 | Curving reflections and small points of candlelight create a rich pattern across the water. |
|  | An artisan shapes a towering translucent ice lantern in a crowded workshop, surrounded by chips and carved panels. | new_year | 8 | 9 | Intricate ice patterns and scattered tools offer a strong mix of fine detail and bold form. |
|  | A neighborhood square circles around a broad communal brazier while residents share steaming bowls at the turn of the year. | new_year | 8 | 9 | The brazier anchors the square while paving, faces, bowls, and facades supply many distinct details. |
| ✅ | A mountain observatory opens its dome to the first clear dawn of the new year, with a small crew gathered on the snow-packed platform. | new_year | 9 | 8 | The dome's geometry frames a dramatic change in light across the landscape and equipment. |
|  | A coastal village welcomes the new year at dawn as residents carry bright woven sails down to a sheltered stone beach. | new_year | 8 | 9 | The descending path links detailed village textures to a richly patterned shoreline. |
| ✅ | New-year fireworks bloom above a broad river gorge while dark cliffs and a distant settlement hold the lower half of the view. | new_year | 9 | 8 | Layered cliffs and contrasting bursts of light balance open dark space with intricate detail. |
|  | A lone ice fisherman tends a tiny shelter on a vast frozen salt basin, its wind-scoured surface etched with dark fissures. | winter | 8 | 8 | Broad bands of ice and intricate cracks create satisfying shifts between large and small pieces. |
|  | Frost has silvered the glass panes and dense winter plants of a sprawling botanical conservatory. | winter | 7 | 9 | Repeating panes, layered foliage, and delicate frost patterns offer rich piece-to-piece detail. |
|  | A directly overhead view finds three ice-fishing shelters and their scattered gear arranged across a dark frozen lake. | winter | 7 | 9 | The graphic contrast between circular holes, tracks, and open ice makes an engaging assembly. |
|  | A bundled sculptor carves a towering abstract snow figure in a quiet city square after fresh snowfall. | winter | 8 | 8 | The sculptor, tools, and evolving form provide a clear focal point surrounded by fine snow detail. |
|  | A winter sea presses against a black-rock headland where seabirds balance on ledges above foaming water. | winter | 8 | 8 | Strong diagonal rock forms and intricate surf keep the composition energetic and varied. |
|  | A solitary mountain refuge stands on a wind-carved ridge above a wide basin of untouched snow. | winter | 8 | 8 | Large quiet snowfields are balanced by the precise textures of the ridge and refuge. |
|  | A potter works beside a small wood stove in a winter studio, with glazed bowls cooling on frost-edged shelves. | winter | 7 | 9 | Tools, pottery, shelves, and contrasting light make the compact interior rewarding to assemble. |
|  | A riverfront neighborhood gathers around a tall evergreen sculpture of woven branches as the new year begins. | new_year | 8 | 8 | The central form anchors a broad city scene filled with repeating windows and textured reflections. |
|  | A festive midnight supper is arranged on a long table with citrus, dark bread, brass dishes, and folded linen napkins. | new_year | 7 | 9 | The overhead layout turns varied foods, vessels, and cloth patterns into a lively object puzzle. |
|  | Friends gather around a high desert fire bowl beneath a broad, dark winter sky on the first night of the year. | new_year | 8 | 8 | The circular gathering creates a strong focal arrangement surrounded by richly textured desert ground. |
|  | A family of lantern makers tests a row of sculptural paper lanterns in a quiet riverside courtyard before the new-year gathering. | new_year | 7 | 9 | Layered lantern shapes and their translucent surfaces make a luminous, highly textured scene. |
|  | A new-year craft table is covered with carved wooden charms, braided cords, folded paper shapes, and bowls of colored thread. | new_year | 7 | 9 | Small handmade objects create a dense arrangement of varied shapes, fibers, and wood grain. |
|  | A narrow footbridge crosses a snowbound ravine beneath tall evergreens whose trunks are striped with old ice. | winter | 7 | 8 | The vertical trunks and crossing bridge break up the snowy terrain into satisfying sections. |
|  | A rooftop table is set with small celebratory sweets, dried fruit, and ceramic cups beneath a canopy of winter-bare branches. | new_year | 7 | 8 | Distinct food shapes, ceramics, and branch shadows make the intimate arrangement pleasingly intricate. |
|  | A frost-encrusted window ledge holds a pair of skates, a wool scarf, and a small bowl of sugared plums. | winter | 6 | 8 | Distinct materials and fine frost details reward close inspection without crowding the scene. |
|  | A pair of hand-knit mittens, a carved wooden sled, and a tin cup of tea rest on a weathered bench dusted with snow. | winter | 6 | 8 | The varied shapes and tactile surfaces make a cozy, detail-rich arrangement. |
