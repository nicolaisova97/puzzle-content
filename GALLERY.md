# Batch review

- Images: **4** accepted, **6** held in reserve (warm palette), 0 auto-rejected.
- Run cost: **$0.500** (cap $1.50), provider `openai`, model `gpt-image-2.6-sunburst`.
- Warm palettes: **3/4** (cap 33%) — ⚠️ too warm.
- Styles: {'photo': 1, 'vintage_book': 2, 'painterly': 1}
- Palettes: {'cold_blue': 1, 'warm': 3} · Times: {'day': 3, 'night': 1}

## Reject from your phone

Comment on this PR with, e.g. `reject: id1, id2` to drop those pictures. **Merge = approve the rest.**

| preview | id (copy to reject) | title | style · palette · time | quality | AI | assemble | puzzle (sharp·flat·zones·twin·tone) | warmth |
|---|---|---|---|---|---|---|---|---|
| <img src="site/previews/flowers_night_blooming_01.webp" width="150"> | `flowers_night_blooming_01` | Цветение в оранжерее / Glasshouse Night Bloom | photo · cold_blue · day | **high** | 9/10 | 9/10 | 374.3·0.0·8·0.312·0.331 | -0.1 |
| <img src="site/previews/flowers_conservatorys_tile_01.webp" width="150"> | `flowers_conservatorys_tile_01` | Ночной фонтан / Night Conservatory | vintage_book · warm · night | **high** | 9/10 | 9/10 | 797.0·0.0·8·0.208·0.35 | 0.244 |
| <img src="site/previews/food_street_cook_01.webp" width="150"> | `food_street_cook_01` | Лепёшки на рынке / Market Flatbreads | vintage_book · warm · day | **high** | 9/10 | 9/10 | 394.5·0.0·8·0.083·0.485 | 0.389 |
| <img src="site/previews/food_cozy_supper_01.webp" width="150"> | `food_cozy_supper_01` | Зимний хот-пот / Winter Hot Pot | painterly · warm · day | **high** | 10/10 | 10/10 | 330.1·0.0·8·0.042·0.681 | 0.338 |

## Резерв (тёплая палитра — НЕ публикуется; выбери отсюда вручную)

Все кадры прошли судью (AI 9/10) и были хороши, но тёплые. Раньше их срезал
diversity-бэкстоп как «отклонённые»; теперь они перенесены в `pool/reserve/`
(полные — `pool/reserve/images/<id>.webp`, превью — `pool/reserve/previews/`) и
в каталог не попадают. Чтобы опубликовать любой — скажи id, верну его в `site/`.
Пороги twin/tone тут ни при чём: ни один не был отклонён по собираемости.

| preview | id | тема | сюжет |
|---|---|---|---|
| <img src="pool/reserve/previews/food_colorful_candy_01.webp" width="150"> | `food_colorful_candy_01` | food | candy-maker's cooling table: striped boiled sweets, molds, sugar crystals |
| <img src="pool/reserve/previews/food_sushi_chef_01.webp" width="150"> | `food_sushi_chef_01` | food | sushi chef arranging nigiri among rice bowls, bamboo mats, radish flowers |
| <img src="pool/reserve/previews/food_pastry_chef_01.webp" width="150"> | `food_pastry_chef_01` | food | pastry chef piping cream rosettes onto fruit tarts, berries, sugared crumbs |
| <img src="pool/reserve/previews/food_baker_pulls_01.webp" width="150"> | `food_baker_pulls_01` | food | baker pulling braided loaves from a brick oven, flour sacks, cooling racks |
| <img src="pool/reserve/previews/flowers_glasshouse_bench_01.webp" width="150"> | `flowers_glasshouse_bench_01` | flowers | glasshouse bench: jewel-toned orchids, hanging roots, tiny pots, misted can |
| <img src="pool/reserve/previews/flowers_botanists_crowded_01.webp" width="150"> | `flowers_botanists_crowded_01` | flowers | botanist's worktable: seed envelopes, lenses, pressed blooms, fresh flowers |

> Примечание по категории «Еда»: по твоему правилу бэкстоп к ней применяться не
> должен. Эти 4 food-кадра уже сгенерированы в этом прогоне до смены правила, их
> метаданные (title/tags) не сохранились, а регенерацию ты запретил — поэтому
> публиковать их «на лету» нельзя, они лежат в резерве. Назови id — опубликую.
> Правило «для food бэкстоп не применять» имеет смысл закрепить в конвейере на
> будущие партии (отдельная правка, по твоему согласию).

## Creative director — 12/41 ideas chosen (`gpt-6-luna`)

| ✓ | idea | theme | wow | puzzle | note |
|---|---|---|---|---|---|
| ✅ | Night-blooming cereus flowers unfurl among sculptural cactus stems and lantern-lit glasshouse shelves. | flowers | 9 | 9 | Unusual blossoms and intricate greenhouse structures fill the frame with contrasting forms. |
| ✅ | A glasshouse bench displays jewel-toned orchids, hanging roots, tiny pots and a watering can beaded with mist. | flowers | 9 | 9 | Distinct orchid shapes and layered greenhouse objects make a visually rich assembly. |
| ✅ | A conservatory’s tiled fountain is ringed with water lilies, potted ferns and a frog perched on a leaf. | flowers | 9 | 9 | Water patterns, tilework and abundant plants create a cohesive, richly textured scene. |
| ✅ | A baker pulls braided loaves from a brick oven while flour sacks, cooling racks and seed bowls crowd the kitchen. | food | 9 | 9 | Glowing oven bricks and varied loaves create strong shapes and richly textured surroundings. |
| ✅ | A pastry chef pipes tiny cream rosettes onto fruit tarts amid piping bags, berries and sugared crumbs. | food | 9 | 9 | The chef’s careful action and miniature pastry decorations offer an abundance of fine detail. |
| ✅ | A street-food cook flips stuffed flatbreads beside sizzling pans, spice bowls and baskets of fresh herbs. | food | 9 | 9 | A dramatic cooking moment combines intricate utensils, ingredients and expressive motion. |
| ✅ | A colorful candy-maker’s cooling table is covered with striped boiled sweets, molds, paper twists and sugar crystals. | food | 9 | 9 | Bright candy patterns and intricate tools create a playful feast of small shapes. |
| ✅ | A sushi chef arranges tiny nigiri among rice bowls, bamboo mats, radish flowers and polished fish slices. | food | 9 | 9 | Careful handwork and precise food shapes give the image intricate, well-defined details. |
| ✅ | A cozy hot-pot supper bubbles at the center of a table surrounded by mushrooms, greens, tofu and dipping sauces. | food | 9 | 9 | The central pot and neatly arranged ingredients make a detailed, cohesive composition. |
| ✅ | A botanist’s crowded worktable holds labeled seed envelopes, magnifying lenses, pressed blooms and freshly gathered flowers. | flowers | 8 | 9 | Tiny tools, petals and paper details make every corner rewarding to explore. |
| ✅ | A hatbox overflows with garden roses, ranunculus, trailing ribbons and a tiny tucked-away ladybug. | flowers | 8 | 9 | The circular box, dense blooms and hidden ladybug offer satisfying shapes and a sweet discovery. |
| ✅ | A flower-covered handcart carries buckets of dahlias, snapdragons and leafy stems through a cobbled lane. | flowers | 8 | 9 | Buckets, cobbles and tightly packed blooms create varied textures across the whole scene. |
|  | A florist trims lilies and stocks at a backroom bench crowded with twine, shears and leafy offcuts. | flowers | 8 | 9 | The active florist and busy workbench provide a lively mix of tools, stems and blossoms. |
|  | Bright poppies and blue cornflowers weave through a stone stairway where a tiny snail climbs a leaf. | flowers | 8 | 9 | Flower clusters, old stonework and the miniature snail keep the entire frame engaging. |
|  | A sculpted topiary arch is threaded with climbing clematis, tiny bells and a robin carrying nesting moss. | flowers | 8 | 9 | The patterned arch frames dense flowers and a small bird with plenty to discover. |
|  | A rain-soaked window ledge is crowded with cyclamen pots, fallen blossoms and a curled sleeping kitten. | flowers | 8 | 9 | The blooms, rain trails and hidden kitten make a cozy, detail-rich scene. |
|  | A wreath-maker’s lap is surrounded by a half-finished wreath of seed pods, strawflowers and tiny bells. | flowers | 8 | 9 | The circular arrangement and scattered materials offer clear shapes and intricate textures. |
|  | A vintage bicycle leans against a brick wall with its front basket spilling cosmos, asters and trailing ivy. | flowers | 8 | 9 | Floral abundance contrasts with bicycle spokes, brick and a little sparrow on the handlebar. |
|  | A family folds dumplings around a crowded kitchen table scattered with flour, bamboo steamers and dipping bowls. | food | 8 | 9 | Hands, pleated dumplings and patterned bowls make a lively scene full of small details. |
|  | A steaming pot of saffron fish stew sits among lemons, mussel shells, herbs and crusty bread on a tiled counter. | food | 8 | 9 | Colorful ingredients, steam and tile patterns make the whole composition inviting to assemble. |
|  | A midnight noodle supper fills a small kitchen table with broth bowls, scallions, chopsticks and a curious cat. | food | 8 | 9 | Steaming bowls and scattered garnishes form a lively composition with a playful hidden cat. |
|  | A family rolls fresh pasta together around a long board dusted with flour and surrounded by ravioli trays. | food | 8 | 9 | Different hand motions, pasta shapes and floury tools make the shared activity engaging throughout. |
|  | A fruit preserver stirs plum jam in a copper pan as clean jars, cloth covers and cinnamon sticks fill the counter. | food | 8 | 9 | The stirring action, glossy fruit and canning details create a warm, satisfying puzzle scene. |
|  | A baker decorates gingerbread animals with icing at a flour-dusted table scattered with cutters and candied peel. | food | 8 | 9 | Whimsical biscuits, fine icing and baking tools offer delightful details in every corner. |
|  | A harvest kitchen counter is crowded with roasted squash, sliced apples, walnuts, thyme and a tray of golden galette. | food | 8 | 9 | Seasonal produce and pastry layers create an appealing mix of colors and textures. |
|  | A cheese-maker checks fresh rounds on wooden shelves while baskets of herbs, cloths and milk pails fill the dairy room. | food | 8 | 9 | Repeating cheese rounds and varied dairy tools create a richly detailed, harmonious scene. |
|  | A tabletop fondue supper features a bubbling cheese pot, skewered vegetables, crusty bread and tiny dipping bowls. | food | 8 | 9 | The bubbling centerpiece and many colorful accompaniments make the table fun to assemble. |
|  | Rain pearls cling to layered magnolia blossoms as a small green beetle explores the branching stems. | flowers | 8 | 8 | Overlapping petals, droplets and lively insect details create a richly varied image. |
|  | A child gathers marigolds into a woven basket among fallen petals, seed heads and curious butterflies. | flowers | 8 | 8 | A gentle moment in action is surrounded by varied blossoms, basket weave and fluttering details. |
|  | A potter’s shelf displays hand-painted ceramic vases filled with anemones, sweet peas and trailing greenery. | flowers | 7 | 9 | Different vase patterns and flower silhouettes create appealing piece-to-piece variety. |
|  | Golden evening primroses open along a rocky path as moths hover among grasses and tiny white flowers. | flowers | 8 | 8 | Layered grasses, blossoms and moths keep the natural scene detailed from edge to edge. |
|  | A gardener ties sweet peas to a trellis crowded with tendrils, blossoms, copper tags and tiny harvest baskets. | flowers | 7 | 9 | The gardener’s hands and intricate climbing stems give the composition lots of small, satisfying details. |
|  | A mountain meadow’s dense cushion of alpine gentians, edelweiss and miniature grasses shelters a tiny marmot. | flowers | 8 | 8 | The small-scale flowers and hidden marmot reward close looking without leaving empty ground. |
|  | A flower crown rests on a lace-covered sewing basket beside loose violets, ribbons, pins and a sleeping moth. | flowers | 7 | 9 | Fine lace, colorful petals and sewing notions create many distinct puzzle-piece zones. |
|  | A close-packed pantry shelf holds jars of pickled vegetables, folded cloths, spice tins and stacked crockery. | food | 7 | 9 | Labels are absent, but jar contents, lids and patterned dishes still provide abundant visual variety. |
|  | A cheese board is arranged with honeycomb, pears, walnuts, tiny pickles and crumbly wedges on a checked cloth. | food | 7 | 9 | The varied shapes and textures of fruit, cheese and cloth make every area distinct. |
|  | A picnic basket spills pastries, apples, cheese and folded napkins across a richly patterned blanket under leafy branches. | food | 8 | 8 | The packed basket, food shapes and blanket motifs fill the frame with varied patterns. |
|  | Two friends weave daisy chains beneath a canopy of clover, loose petals and busy bumblebees. | flowers | 7 | 8 | Hands in motion, tiny flowers and bees give the scene plenty of charming puzzle detail. |
|  | A shallow porcelain bowl holds floating camellias, fern fronds and scattered petals beside a carved comb. | flowers | 7 | 8 | Petal patterns and delicate reflections make a calm composition with many small distinctions. |
|  | A breakfast tray holds soft-boiled eggs, toast soldiers, radishes and a tiny pot of tea beside a rumpled quilt. | food | 7 | 8 | Small breakfast details and quilt stitching make this cozy scene easy to explore piece by piece. |
|  | A bowl of steaming lentil soup rests on a crowded supper table with flatbread, olives, herbs and mismatched spoons. | food | 7 | 8 | The hearty meal is framed by varied bowls, woven bread and finely scattered garnishes. |
