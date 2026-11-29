# Batch review

- Images: **17** accepted, 3 auto-rejected.
- Run cost: **$0.872** (cap $3.00), provider `openai`, model `gpt-image-2.6-sunburst`.
- Warm palettes: **6/17** (cap 33%) — ⚠️ too warm.
- Styles: {'photo': 4, 'painterly': 3, 'watercolor': 3, 'vintage_book': 2, 'ukiyoe': 2, 'stained_glass': 2, 'folk': 1}
- Palettes: {'cold_blue': 3, 'warm': 6, 'night': 3, 'snow_white': 3, 'pastel': 2} · Times: {'morning': 4, 'night': 4, 'fog': 4, 'snow': 4, 'day': 1}

## Reject from your phone

Comment on this PR with, e.g. `reject: id1, id2` to drop those pictures. **Merge = approve the rest.**

| preview | id (copy to reject) | title | style · palette · time | quality | AI | warmth |
|---|---|---|---|---|---|---|
| <img src="site/previews/new_year_families_watch_01.webp" width="150"> | `new_year_families_watch_01` | Зимний фейерверк / Winter Fireworks | photo · cold_blue · morning | **high** | 9/10 | -0.155 |
| <img src="site/previews/christmas_artisan_blows_01.webp" width="150"> | `christmas_artisan_blows_01` | Мастер стеклодув / Glassblower's Shop | painterly · warm · night | **high** | 10/10 | 0.345 |
| <img src="site/previews/winter_travellers_board_01.webp" width="150"> | `winter_travellers_board_01` | Зимняя посадка / Snowbound Boarding | watercolor · night · fog | **high** | 9/10 | -0.117 |
| <img src="site/previews/winter_hikers_study_01.webp" width="150"> | `winter_hikers_study_01` | Ледяной водопад / Frozen Falls | vintage_book · snow_white · snow | **high** | 9/10 | -0.02 |
| <img src="site/previews/winter_harbor_seals_01.webp" width="150"> | `winter_harbor_seals_01` | Тюлени у причала / Seals by the Harbor | ukiyoe · warm · morning | **high** | 9/10 | 0.23 |
| <img src="site/previews/winter_climbers_pick_01.webp" width="150"> | `winter_climbers_pick_01` | Ледяной грот / Grotto Climbers | stained_glass · pastel · night | **high** | 9/10 | -0.145 |
| <img src="site/previews/new_year_residents_gather_01.webp" width="150"> | `new_year_residents_gather_01` | Зимняя площадь / Winter Square | photo · warm · fog | **high** | 8/10 | 0.222 |
| <img src="site/previews/new_year_bell_keeper_01.webp" width="150"> | `new_year_bell_keeper_01` | Хранитель часов / Winter Clockkeeper | photo · snow_white · snow | **high** | 9/10 | -0.007 |
| <img src="site/previews/new_year_procession_carrie_01.webp" width="150"> | `new_year_procession_carrie_01` | Фонарный путь / Lantern Procession | painterly · cold_blue · morning | **high** | 9/10 | -0.083 |
| <img src="site/previews/new_year_small_fishing_01.webp" width="150"> | `new_year_small_fishing_01` | Праздник в гавани / Harbor Festival | watercolor · warm · day | **high** | 9/10 | 0.239 |
| <img src="site/previews/new_year_midnight_train_01.webp" width="150"> | `new_year_midnight_train_01` | Полночный поезд / Midnight Train | vintage_book · pastel · night | **high** | 9/10 | 0.077 |
| <img src="site/previews/new_year_guests_dance_01.webp" width="150"> | `new_year_guests_dance_01` | Танец в оранжерее / Midnight Greenhouse | ukiyoe · night · fog | **high** | 9/10 | -0.087 |
| <img src="site/previews/new_year_river_ferry_01.webp" width="150"> | `new_year_river_ferry_01` | Праздник на реке / Midnight River Ferry | folk · warm · snow | **high** | 9/10 | 0.312 |
| <img src="site/previews/new_year_children_arrange_01.webp" width="150"> | `new_year_children_arrange_01` | Снежные фонари / Snow Lantern Path | stained_glass · cold_blue · morning | **high** | 9/10 | -0.131 |
| <img src="site/previews/christmas_toymakers_paint_01.webp" width="150"> | `christmas_toymakers_paint_01` | Мастерская игрушек / Toymakers' Workshop | photo · warm · night | **high** | 9/10 | 0.255 |
| <img src="site/previews/christmas_decorated_street_01.webp" width="150"> | `christmas_decorated_street_01` | Рождественский трамвай / Christmas Tram | painterly · night · fog | **high** | 9/10 | -0.027 |
| <img src="site/previews/christmas_choir_sings_01.webp" width="150"> | `christmas_choir_sings_01` | Хор в снежной обители / Cloister Carolers | watercolor · snow_white · snow | **high** | 9/10 | 0.004 |

## Auto-rejected (below quality threshold)

- `winter_city_tram_01` — score 9/10: batch too warm — diversity backstop
- `new_year_clockwork_toys_01` — score 9/10: batch too warm — diversity backstop
- `christmas_baker_arranges_01` — score 9/10: batch too warm — diversity backstop

## Creative director — 20/69 ideas chosen (`gpt-6-luna`)

| ✓ | idea | theme | wow | puzzle | note |
|---|---|---|---|---|---|
| ✅ | Families watch fireworks above a snowy riverbank where skiffs, reeds and lantern-lit steps reflect the bursts of colour. | new_year | 9 | 9 | Reflections, fireworks and foreground gatherings make the whole frame sparkle with detail. |
| ✅ | Clockwork toys and tiny brass gears cover a watchmaker’s bench as the maker sets a miniature midnight display in motion. | new_year | 9 | 9 | Fine mechanisms and small tools reward patient assembling and close looking. |
| ✅ | An artisan blows a glass ornament beside a furnace while shelves display delicate baubles, tools and curling ribbons. | christmas | 9 | 9 | Reflective ornaments and specialized tools make a visually intricate workshop. |
| ✅ | Travellers board a small steam train at a snowbound station as swirling steam mingles with falling flakes. | winter | 8 | 9 | Carriage windows, luggage, steam and snow-covered platform details keep the scene varied. |
| ✅ | Hikers study a frozen waterfall where blue ice curtains hang above a jumble of snowy boulders. | winter | 9 | 8 | Layered ice, rock shapes and tiny hikers give the dramatic scene strong puzzle variety. |
| ✅ | Harbor seals lounge on broken ice near a working fishing boat, coiled nets and a row of snow-dusted buoys. | winter | 8 | 9 | Animals, boat gear and broken ice provide varied shapes and appealing focal points. |
| ✅ | A bright red city tram rounds a snowy bend past bundled passengers, shop windows and decorated streetlamps. | winter | 8 | 9 | The tram anchors a busy composition of rails, passengers and detailed façades. |
| ✅ | Ice climbers pick their way through a blue ice grotto where icicles frame ropes, packs and crystalline ledges. | winter | 9 | 8 | Shimmering ice formations and small climbing details make a striking close puzzle. |
| ✅ | Residents gather around a glowing fir tree in a snowy town square decorated with lanterns, benches and ice sculptures. | new_year | 8 | 9 | The tree is surrounded by lively people, ornate ice and small festive details. |
| ✅ | A bell keeper winds the gears of an ornate town clock while bundled onlookers gather in the decorated courtyard below. | new_year | 8 | 9 | Intricate gears, stone carvings and clustered figures make a rewarding assembly. |
| ✅ | A procession carries glowing paper lanterns through a narrow snowy lane lined with balconies, baskets and evergreen garlands. | new_year | 8 | 9 | Lantern shapes and richly dressed façades create detail throughout the winding view. |
| ✅ | Small fishing boats drift through a harbour decorated with festive lights as crews wave from their brightly painted decks. | new_year | 8 | 9 | Rigging, reflections and boat details create a colourful, tightly packed puzzle. |
| ✅ | A midnight train eases through a snowy station as passengers wave from its glowing windows and porters carry parcels. | new_year | 8 | 9 | The long train, window vignettes and busy platform make plenty of distinct puzzle zones. |
| ✅ | Guests dance among citrus trees and potted herbs inside a glass greenhouse strung with tiny lights for midnight. | new_year | 8 | 9 | Glass panes, foliage, lights and moving figures offer intricate details everywhere. |
| ✅ | A river ferry carries bundled celebrants past decorated piers, moored boats and reflections from the town’s midnight lights. | new_year | 8 | 9 | The ferry deck and layered harbour reflections make the water scene richly detailed. |
| ✅ | Children arrange snow lanterns along a winding garden path while parents refill them and a curious rabbit watches nearby. | new_year | 8 | 9 | Glowing lanterns, footprints, garden details and the hidden rabbit invite exploration. |
| ✅ | A baker arranges tiny gingerbread cottages on a frost-edged windowsill beside icing bowls, sugared fruit and evergreen sprigs. | christmas | 8 | 9 | Each cottage has different icing details, with plenty of little baking props to find. |
| ✅ | Toymakers paint wooden animals and wind miniature trains at a crowded workshop bench under warm pendant lamps. | christmas | 8 | 9 | Tools, toys, paint pots and wood shavings make every area a discovery. |
| ✅ | A decorated street tram carries carolers past shopfronts with wreaths, glowing windows and snow-laden awnings. | christmas | 8 | 9 | The tram’s passengers and detailed façades make a colourful, tightly composed scene. |
| ✅ | A choir sings in a candlelit stone cloister where evergreen garlands wind around pillars and a cat naps near a music stand. | christmas | 8 | 9 | Repeating arches, garlands and a tucked-away cat offer detail across the frame. |
|  | Skaters follow a lantern-lit trail across a small frozen pond as musicians play beside a decorated evergreen on the bank. | christmas | 8 | 9 | Skaters, lanterns, branches and looping skate marks make a lively composition. |
|  | A fishing village prepares its boats for a snowy Christmas Eve with braided rope, evergreen bows and lanterns on every deck. | christmas | 8 | 9 | Ropes, rigging, boat decorations and harbour details make a dense puzzle scene. |
|  | Gardeners arrange poinsettias and miniature firs inside a conservatory dressed with paper stars and tiny lanterns. | christmas | 8 | 9 | Dense foliage, glass framing and handmade decorations fill the whole view. |
|  | A family reunites at a snowy station as a train arrives, with porters, scarves, parcels and wreaths brightening the platform. | christmas | 8 | 9 | The reunion sits within a busy scene of train details and winter travel objects. |
|  | Gardeners tend winter greens inside a glass conservatory beaded with frost, among citrus pots and hanging tools. | winter | 7 | 9 | Frosted panes, leafy plants and gardening details create a rich patchwork. |
|  | Skiers pause at a winding mountain pass marked by snow poles, wind-bent pines and a tiny trail shelter. | winter | 8 | 8 | S-curving tracks and clustered mountain details guide the eye across the frame. |
|  | Canal keepers work a snow-lined lock while ducks weave between moored narrowboats and frosty ropes. | winter | 7 | 9 | Boats, lock mechanisms, ripples and duck trails break up the snowy scene. |
|  | A bookseller clears snow from a tiny shopfront while a cat watches from a window crowded with plants and lamps. | winter | 7 | 9 | The inviting window, snowy steps and shopfront objects reward close inspection. |
|  | Skiers glide beneath a chairlift crossing a densely forested slope dotted with trail markers and snow-laden branches. | winter | 8 | 8 | Lift cables, skiers and layered trees create movement without a blank expanse. |
|  | An old watermill’s wooden wheel turns beside an icy raceway as a miller clears snow from the stone wall. | winter | 8 | 8 | The wheel’s spokes and the mill’s stone, timber and ice make crisp piece-rich patterns. |
|  | Astronomers adjust a telescope on a snowy ridge beside instrument cases, wind screens and tiny red marker lights. | winter | 8 | 8 | Detailed equipment and textured snow keep the wintry night scene visually full. |
|  | Children race sleds around a snow-covered playground filled with swings, ladders, mittened parents and tire tracks. | winter | 7 | 9 | Playground structures and overlapping tracks create lively, intricate patterns. |
|  | A cosy sitting room prepares for midnight with a decorated fir, a tray of oranges and nuts, and slippers by the hearth. | new_year | 7 | 9 | Furniture, ornaments, hearth objects and patterned textiles fill the intimate scene. |
|  | Neighbours on a crowded rooftop toast the new year among chimney pots, potted evergreens and strings of tiny lights. | new_year | 7 | 9 | Expressive figures and rooftop clutter keep the scene busy from edge to edge. |
|  | Skaters circle an outdoor rink while a fiddler plays beside a warming brazier and spectators lace skates on benches. | new_year | 7 | 9 | Curving skate trails weave through a lively mix of people, props and winter gear. |
|  | Friends celebrate in a late-night laundromat where spinning machines, hanging scarves and paper lanterns brighten the room. | new_year | 7 | 9 | Circular machine doors, laundry and party details make an unusual, texture-rich scene. |
|  | A winter canal-side courtyard fills with neighbours, musicians and scattered confetti beneath balconies draped in evergreen garlands. | new_year | 7 | 9 | The architecture, decorations and small interactions make the scene dense and engaging. |
|  | A village bell ringer pulls the ropes in a timber belfry while below, neighbours gather among snow-covered rooftops. | new_year | 8 | 8 | Timber beams, bells, ropes and the glimpse of rooftops create varied zones. |
|  | Friends tend a rooftop garden at midnight, arranging winter herbs and lanterns beside birdhouses and snow-dusted planters. | new_year | 7 | 9 | Planters, tools, plants and rooftops ensure there is no empty patch. |
|  | A baker pulls trays of braided pastries from the oven while early customers queue outside in the snowy dawn. | new_year | 7 | 9 | Warm baking details contrast with a lively, finely rendered snowy street beyond. |
|  | A New Year choir rehearses in a tiled bathhouse courtyard, surrounded by folded towels, potted bamboo and steaming basins. | new_year | 7 | 9 | Tiles, basins, plants and the choir create an unusual, richly patterned gathering. |
|  | A snowy chapel tucked among dark pines glows with candlelight as villagers approach along a path marked by lanterns. | christmas | 8 | 8 | The chapel, layered trees and lantern-lined path give the scene depth and texture. |
|  | Reindeer nose through the snow in a dawn clearing scattered with pinecones, red berries and fallen branches. | christmas | 8 | 8 | Antlers, winter coats and small woodland details fill the clearing beyond the animals. |
|  | A family prepares a festive supper in a tiled kitchen filled with steaming pots, herb bundles and a sleepy dog beneath the table. | christmas | 7 | 9 | Kitchen activity, patterned tiles and the hidden dog give the scene abundant detail. |
|  | A horse-drawn sleigh carries wrapped parcels along a snowy woodland track as a robin perches on the driver’s lantern. | christmas | 8 | 8 | The sleigh, harness, parcels and woodland textures provide varied areas to assemble. |
|  | A cook stirs a steaming Christmas pudding in a cosy kitchen crowded with copper pans, spice jars and holly sprigs. | christmas | 7 | 9 | Kitchen equipment, ingredients and festive greenery make a rich close-up. |
|  | Apartment neighbours sing carols in a shared courtyard where balconies are decorated with wreaths, stockings and potted firs. | christmas | 7 | 9 | Each balcony offers different decorations, while the carolers animate the centre. |
|  | A candlelit library reading corner is dressed for Christmas with a small fir, stacked books, knitted stockings and a curious cat. | christmas | 7 | 9 | Books, ornaments, furniture and the hidden cat make the cosy corner rewarding to assemble. |
|  | A stable hand brushes a reindeer beside tack hooks, hay bales and a row of small sleigh bells ready for the evening journey. | christmas | 8 | 8 | The reindeer’s details pair well with textured hay, leather tack and bright bells. |
|  | A village bakery opens on Christmas morning with braided loaves cooling inside and bundled neighbours gathering outside its frosted window. | christmas | 7 | 9 | The warm window display, frosted glass and bustling neighbours create a detailed contrast. |
|  | Bundled walkers cross a snow-dusted stone bridge above a bubbling stream, beneath fir branches heavy with snow. | winter | 7 | 8 | Bridge stones, ripples, footprints and evergreen boughs offer varied textures throughout. |
|  | Skaters circle a frozen pond where a child tends a tiny ice-fishing hole and ducks shelter among reeds. | winter | 6 | 9 | Interlaced skate marks, clothing and reed patterns make the ice lively. |
|  | A caretaker sweeps fresh snow from a quiet monastery courtyard lined with lanterns, archways and potted evergreens. | winter | 7 | 8 | Repeating arches and lanterns contrast pleasingly with uneven snow and foliage. |
|  | Beavers gather branches beside an icy creek while water slips around dark stones and snow-covered roots. | winter | 7 | 8 | Fur, sticks, water and ice provide satisfying changes in shape and texture. |
|  | Neighbours build a crooked snowman on a busy apartment stoop crowded with boots, shovels and snow-dusted bicycles. | winter | 6 | 9 | The stoop is packed with small everyday objects, footprints and expressive details. |
|  | Workers pick the last russet apples in a snow-covered orchard, stacking baskets beside carefully pruned trees. | winter | 7 | 8 | Basket patterns, branches, apples and snow create a balanced mix of detail. |
|  | A snowshoe hare nibbles red berries beneath a dense arch of frost-coated shrubs. | winter | 7 | 8 | Fine twigs, berries and the hare’s patterned fur spread detail across the view. |
|  | Visitors explore a snow-covered botanical garden gate decorated with winter berries, clipped hedges and icy ironwork. | winter | 7 | 8 | Ornamental metalwork, garden shapes and berry clusters provide all-over detail. |
|  | A hillside inn hosts a midnight gathering on its terraced steps, with musicians, steaming mugs and snow-dusted pines. | new_year | 7 | 8 | Layered steps, guests and woodland details make the gathering easy to explore. |
|  | Friends share a New Year breakfast of citrus, pastries and steaming tea at a crowded kitchen table as snow falls outside. | new_year | 6 | 9 | Food, crockery, hands and patterned linens create an inviting all-over arrangement. |
|  | Friends gather around a small bonfire on a snowy shore, tending driftwood and sharing hot drinks among tide pools and fishing nets. | new_year | 7 | 8 | The shoreline’s nets, stones, people and firelight keep the composition varied. |
|  | Workers bundle fresh fir trees at a snowy forest edge while a small handcart carries wreaths and pinecones toward the road. | christmas | 7 | 8 | Branches, tied bundles and forest-floor details create an engaging natural texture. |
|  | Friends wrap gifts around a low table crowded with ribbons, dried orange slices, pine sprigs and half-finished bows. | christmas | 6 | 9 | Patterns of paper and ribbon mix with tiny decorations and hands at work. |
|  | Woodland birds gather at a festive seed garland while a squirrel tries to carry off a pinecone beneath snowy branches. | christmas | 7 | 8 | Feathers, seed shapes and frosted twigs offer fine details in every corner. |
|  | A small stable glows with lantern light as visitors bring straw, apples and blankets to the animals on Christmas Eve. | christmas | 7 | 8 | Beams, hay, animals and visitors give the warm scene plenty of tactile detail. |
|  | A dog pulls a little sled of gifts through a snowy courtyard as children hurry after it past stacked logs and lanterns. | christmas | 7 | 8 | The action, scattered footprints and courtyard objects keep the scene lively. |
|  | Chickadees, finches and a squirrel crowd several seed feeders strung between snowy pines. | winter | 6 | 8 | Bird plumage, feeder shapes and layered pine needles fill every corner. |
|  | A flock of woolly sheep noses through snow in a stone-walled field as a shepherd opens a wooden gate. | winter | 6 | 8 | Curly fleece, stonework and scattered grasses make the frame pleasantly intricate. |
|  | Pigeons flutter around a rooftop loft as its keeper scatters grain among snow-covered vents and weather vanes. | winter | 6 | 8 | Feathers, roof tiles and rooftop fixtures create a dense, satisfying composition. |
