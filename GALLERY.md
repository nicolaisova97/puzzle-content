# Batch review

- Images: **6** accepted, **2** held in reserve (warm), 4 auto-rejected.
- Run cost: **$0.501** (cap $3.50), provider `openai`, model `gpt-image-2.6-sunburst`.
- Warm palettes: **2/6** (cap 33%) — ✅ balanced.
- Styles: {'epic_fantasy_paint': 1, 'detailed_cartoon': 1, 'vintage_book': 1, 'ukiyo_poster': 1, 'cyberpunk_neon': 2}
- Palettes: {'warm': 3, 'cold_blue': 3} · Times: {'day': 5, 'evening': 1}

## Reject from your phone

Comment on this PR with, e.g. `reject: id1, id2` to drop those pictures. **Merge = approve the rest.**

| preview | id (copy to reject) | title | style (asked→seen) · profile · time | quality | AI | assemble | max◆ | puzzle (sharp·flat·zones·twin·twin12×16·tone·dark) | warmth |
|---|---|---|---|---|---|---|---|---|---|
| <img src="site/previews/wild_nature_natural_limest_01.webp" width="150"> | `wild_nature_natural_limest_01` | Золотой грот / Golden Grotto | detailed_cartoon→epic_fantasy_paint · architectural · day | **high** | 8/10 | 8/10 | 500 | 403.6·0.0·8·0.5·0.521·0.455·0.009 | 0.258 |
| <img src="site/previews/wildlife_troop_golden_01.webp" width="150"> | `wildlife_troop_golden_01` | Золотые обезьяны / Golden Monkeys | detailed_cartoon · character_scene · day | **high** | 9/10 | 9/10 | 500 | 392.0·0.0·8·0.042·0.057·0.434·0.008 | 0.273 |
| <img src="site/previews/wildlife_giant_manta_01.webp" width="150"> | `wildlife_giant_manta_01` | Коралловый полет / Coral Glide | ukiyo_poster→vintage_book · panoramic · day | **high** | 9/10 | 9/10 | 500 | 390.9·0.0·8·0.458·0.312·0.36·0.002 | -0.044 |
| <img src="site/previews/winter_frozen_waterfall_01.webp" width="150"> | `winter_frozen_waterfall_01` | Ледяной водопад / Frozen Cascade | ukiyo_poster · diagonal · day | **high** | 9/10 | 9/10 | 280 | 362.2·0.0·8·0.521·0.599·0.513·0.006 | -0.024 |
| <img src="site/previews/cyberpunk_vertical_transit_01.webp" width="150"> | `cyberpunk_vertical_transit_01` | Неоновый атриум / Neon Atrium | synthwave_retro→cyberpunk_neon · symmetrical · evening | **high** | 9/10 | 9/10 | 500 | 377.1·0.0·8·0.292·0.24·0.279·0.013 | -0.086 |
| <img src="site/previews/wild_nature_field_towering_01.webp" width="150"> | `wild_nature_field_towering_01` | Город среди скал / City Among the Spires | cyberpunk_neon · symmetrical · day | **high** | 8/10 | 9/10 | 500 | 467.4·0.0·8·0.208·0.026·0.309·0.025 | 0.068 |

## Резерв (тёплая палитра — НЕ публикуется; выбери вручную)

Эти кадры прошли судью, но тёплые сверх лимита. Они в `pool/reserve/` и в каталог не попадают — назови id, чтобы опубликовать. (Категория «Еда» от лимита освобождена.)

| preview | id | категория | style · palette | puzzle (sharp·flat·zones·twin·tone) | warmth |
|---|---|---|---|---|---|
| <img src="pool/reserve/previews/japan_japanese_swordsmiths_01.webp" width="150"> | `japan_japanese_swordsmiths_01` | cities | detailed_cartoon · warm | 328.9·0.0·8·0.312·0.62 | 0.197 |
| <img src="pool/reserve/previews/wild_nature_magnificent_ph_01.webp" width="150"> | `wild_nature_magnificent_ph_01` | nature | detailed_cartoon · cold_blue | 766.3·0.0·7·0.0·0.338 | 0.09 |

## Auto-rejected (puzzle pre-check or vision judge)

Saved in `pool/rejected/` (not published) so you can review them.

- <img src="pool/rejected/previews/winter_tall_glacier_01.webp" width="110"> `winter_tall_glacier_01` — score 7/10: Rich, varied detail across nearly the whole frame makes it engaging to assemble.; The scene appears as a patchwork of distinct landscape and hiker panels rather than one continuous view.; Autumn foliage and flowers make the depicted season differ from the winter batch theme.
- <img src="pool/rejected/previews/winter_pair_lynx_01.webp" width="110"> `winter_pair_lynx_01` — score None/10: puzzle pre-check: pieces look alike (85% of cells have a near-twin > 78%)
- <img src="pool/rejected/previews/winter_field_angular_01.webp" width="110"> `winter_field_angular_01` — score 8/10: Angular shards, fractured ice, waves, and rocky shore provide abundant edge-to-edge detail.; The upper sky is softer and less distinct than the richly textured foreground.; The coastal ice and dark headland closely match the requested subject.
- <img src="pool/rejected/previews/wild_nature_dense_fern_01.webp" width="110"> `wild_nature_dense_fern_01` — score 7/10: Dense foliage, rocks, water, and architecture provide varied details across the frame.; The upper section shifts into a neon industrial city, diverging from the requested natural gorge.; Repeated fern textures may make some small regions moderately challenging.

## Creative director — 12/55 ideas chosen (`gpt-6-luna`)

| ✓ | idea | theme | world | palette family | profile | wow | puzzle |
|---|---|---|---|---|---|---|---|
| ✅ | A tall glacier spills through a narrow mountain valley, its ridged blue ice broken by dark stone and thin crevasse lines. | winter | nature | glacier blue and graphite | panoramic | 10 | 9 |
| ✅ | A Japanese swordsmith’s year-round workshop shows a glowing forge, suspended tools and a newly shaped blade on a workbench. | japan | workshop | charcoal and copper | isometric | 9 | 9 |
| ✅ | A natural limestone cavern opens into a chamber filled with towering mineral columns and shallow amber-toned stone shelves. | wild_nature | nature | limestone and muted ochre | architectural | 9 | 9 |
| ✅ | A troop of golden snub-nosed monkeys moves through a broad-leaved mountain forest, with adults perched among twisting branches and young close by. | wildlife | animals | green and muted gold | character_scene | 9 | 9 |
| ✅ | A giant manta ray glides above a dense coral garden, surrounded by small reef fish and branching corals across the full frame. | wildlife | water | turquoise and coral | panoramic | 9 | 9 |
| ✅ | A frozen waterfall forms broad blue-white curtains over a dark cliff, with no snow cover on the surrounding rock shelves. | winter | water | ice blue and slate | diagonal | 9 | 9 |
| ✅ | A pair of lynx moves through a dense stand of frost-rimmed birch trunks, their spotted coats visible between pale stems. | winter | animals | white and ash gray | environmental | 9 | 9 |
| ✅ | A vertical cyberpunk transit atrium stacks quiet walkways around a deep central void, with abstract, textless light panels embedded in the walls. | cyberpunk | architecture | cyan and magenta | symmetrical | 9 | 9 |
| ✅ | A magnificent phoenix with layered ivory and green plumage rests on a high natural stone outcrop above a field of wind-shaped grasses. | wild_nature | fantasy_landscape | ivory and emerald | character_scene | 9 | 9 |
| ✅ | A field of angular ice shards rises from a frozen coastal shelf, backed by a dark, bare headland and a cold gray horizon. | winter | water | ice white and deep slate | diagonal | 9 | 9 |
| ✅ | A dense fern gorge fills the frame with overlapping fronds, mossy boulders and a narrow ribbon of earth winding through the understory. | wild_nature | nature | green monochrome | environmental | 8 | 9 |
| ✅ | A field of towering sandstone fins rises from a pale desert floor, their shadows forming a maze of long geometric bands. | wild_nature | nature | sand terracotta ochre | symmetrical | 9 | 8 |
|  | A snow leopard threads across a steep, wind-scoured ridge among broken gray rock and sparse alpine grass. | wildlife | animals | stone gray and pale gold | diagonal | 9 | 8 |
|  | A cluster of tree frogs clings to giant waxy leaves above a forest floor of curled vines and fallen seed capsules. | wildlife | animals | lime and deep green | close_up | 8 | 9 |
|  | An immense redwood grove rises from a floor of needles and fallen cones, its immense trunks cropped by the upper edge of the scene. | wild_nature | nature | forest green and umber | environmental | 9 | 8 |
|  | A huge field of wind-polished ice hummocks stretches across a frozen plain, interrupted by dark fissures and exposed blue-gray ice. | winter | nature | icy blue and charcoal | panoramic | 9 | 8 |
|  | A wind-polished mountain pass cuts between bare black peaks, with thin ice tracing the shadowed gullies. | winter | nature | black, silver and cold blue | panoramic | 9 | 8 |
|  | A cyberpunk street-food stall occupies a cramped underpass, where a cook tends steaming pans beneath abstract, glyph-free light panels. | cyberpunk | character | acid green and plum | character_scene | 8 | 9 |
|  | A crowded cyberpunk rooftop greenhouse layers hydroponic trays, thick cables and translucent shade screens above the city’s distant glow. | cyberpunk | nature | emerald and electric cyan | top_down | 8 | 9 |
|  | A flock of flamingos feeds in a shallow salt lagoon, their curved forms scattered between pale mineral islands. | wildlife | water | coral pink and pale aqua | top_down | 8 | 9 |
|  | A natural amphitheater of layered red cliffs encloses a sparse grove of hardy junipers and a narrow sandy basin. | wild_nature | nature | red earth and sage | panoramic | 9 | 8 |
|  | A steep Japanese village roofscape steps down a hillside, with tiled eaves, narrow lanes and small pockets of green between homes. | japan | architecture | slate blue and earthy green | isometric | 8 | 9 |
|  | A group of mountain goats picks its way along a frost-coated cliff ledge, with bare stone terraces descending into a shadowed ravine. | winter | animals | cool gray and cream | environmental | 9 | 8 |
|  | A band of wild yaks stands on a bare winter ridge, their shaggy coats stirring in the wind above a valley of frozen grass. | winter | animals | dark brown and frost gray | character_scene | 9 | 8 |
|  | A cedar-shaded Japanese temple stair climbs past weathered stone guardians to a compact vermilion-roofed sanctuary. | japan | architecture | moss green and muted vermilion | diagonal | 8 | 8 |
|  | An original fictional vehicle with a low wedge-shaped body and exposed turbine-like rear vents speeds along a red-rock desert track. | cars | mechanics | sand terracotta ochre | diagonal | 8 | 8 |
|  | An original fictional vehicle with a long tapered nose and offset cabin rests beneath towering salt-crust formations in a dry basin. | cars | nature | chalk white and mineral blue | symmetrical | 8 | 8 |
|  | An original fictional vehicle with a segmented canopy and compact six-wheel frame climbs a steep basalt track beneath a vast plateau. | cars | nature | slate and burnt sienna | panoramic | 8 | 8 |
|  | A wind-shaped grove of ancient baobabs stands over a carpet of dry grass and scattered seed pods on a broad savanna. | wild_nature | nature | earthy ochre and olive | panoramic | 8 | 8 |
|  | A giant old-growth cedar has fallen across a forest hollow, its exposed root plate revealing layered soil, moss and tiny plants. | wild_nature | nature | earthy green and brown | diagonal | 7 | 9 |
|  | A pair of cranes performs a measured courtship display in a grassy wetland, their long silhouettes separated by a field of sedges. | wildlife | animals | earthy green and ivory | symmetrical | 8 | 8 |
|  | A family of elephants crosses a dry woodland clearing between thornless trees, with a small calf walking protected between adults. | wildlife | animals | dusty earth tones | environmental | 8 | 8 |
|  | A solitary musk ox stands on a frost-hardened tundra slope among pale grasses and exposed dark stones. | winter | animals | frost gray and muted brown | character_scene | 8 | 8 |
|  | A group of wild horses bunches together on a dry, frost-crusted steppe, their breath faintly visible in the cold air. | winter | animals | cool earth and gray | environmental | 8 | 8 |
|  | An original fictional city car with a rounded three-part canopy sits in a quiet rooftop service bay among modular repair equipment. | cyberpunk | mechanics | violet and yellow | isometric | 8 | 8 |
|  | An original fictional courier vehicle with a split rear pod and narrow luminous wheel rings rests on a raised maintenance turntable. | cyberpunk | mechanics | red and black | close_up | 8 | 8 |
|  | A lone original fictional vehicle with an asymmetrical cabin is parked on a wide elevated landing pad, surrounded by angular ventilation fins. | cyberpunk | architecture | silver and teal | diagonal | 8 | 8 |
|  | A broad alpine meadow is filled with tiny purple gentians, pale grasses and scattered glacial stones beneath a high ridgeline. | wild_nature | nature | violet and yellow-green | environmental | 8 | 8 |
|  | A solitary giant tortoise crosses a sun-baked volcanic plain dotted with low succulents and rough black lava fragments. | wildlife | animals | black lava and sage | close_up | 8 | 8 |
|  | A group of river otters rests on a sun-warmed rock shelf, grooming and watching one another beside a fast, clear stream. | wildlife | animals | earthy brown and clear blue | character_scene | 8 | 8 |
|  | A pair of saiga antelopes moves across a broad winter grassland where frost outlines the seed heads and dark soil remains exposed. | winter | animals | frost beige and charcoal | panoramic | 8 | 8 |
|  | A winter grove of bare silver birches stands over a frozen marsh, where dark reeds puncture the thin crust of ice. | winter | nature | silver and charcoal | symmetrical | 8 | 8 |
|  | An original fictional vehicle with a high enclosed canopy and wide ribbed wheels crosses a dry frozen basin marked by pale mineral bands. | winter | mechanics | frost gray and muted ochre | diagonal | 8 | 8 |
|  | A winter flock of ravens gathers on a bare, frost-coated limestone escarpment, with their dark shapes distributed across the ledges. | winter | animals | black and frost white | panoramic | 8 | 8 |
|  | A frozen mountain tarn lies beneath a bare ridgeline, its cracked ice surface dusted with thin frost rather than snow. | winter | water | icy blue and pale gray | top_down | 8 | 8 |
|  | A narrow old-town Japanese lane bends between dark timber shopfronts with plain indigo noren curtains and rain-dark paving. | japan | architecture | ink blue and warm timber | environmental | 7 | 8 |
|  | A steep Japanese hillside is patterned with narrow tea fields, a solitary cedar and small winding footpaths. | japan | nature | layered greens | panoramic | 7 | 8 |
|  | A giant bronze temple bell hangs in close detail within a shadowed Japanese pavilion, its surface marked by age and use. | japan | objects | bronze and umber | close_up | 8 | 7 |
|  | A wind-carved desert arch rises alone above a field of dark gravel, with distant mesas fading into a quiet horizon. | wild_nature | nature | ochre and charcoal | close_up | 8 | 7 |
|  | A compact stone observatory stands alone on a snowless winter plateau, its small copper dome rimed with frost beneath a pale sky. | winter | architecture | slate and frosted copper | architectural | 8 | 7 |
|  | A flock of ptarmigan forages among frost-coated dwarf shrubs and dark volcanic stones on an open winter moor. | winter | animals | frost white and charcoal | top_down | 7 | 8 |
|  | A Japanese cedar forest surrounds a small stone water channel, with broad stepping slabs crossing the current beneath dense green shade. | japan | nature | deep green and gray | diagonal | 7 | 8 |
|  | A Japanese riverside fish weir forms a repeating lattice across a shallow stream, with smooth stones visible beneath the flowing water. | japan | water | gray green and pale stone | top_down | 7 | 8 |
|  | A completely original fictional vehicle with a tall narrow cabin and oversized faceted wheels pauses among sculpted desert dunes. | cars | nature | sand and muted teal | environmental | 7 | 7 |
|  | A quiet Japanese tea-house courtyard is arranged around a sculptural stone basin, clipped pines and broad raked gravel. | japan | nature | green monochrome and pale stone | top_down | 6 | 7 |
