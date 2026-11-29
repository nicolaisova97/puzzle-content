# Batch review

- Images: **10** accepted, 2 auto-rejected.
- Run cost: **$0.531** (cap $4.00), provider `openai`, model `gpt-image-2.6-sunburst`.
- Warm palettes: **3/10** (cap 33%) — ✅ balanced.
- Styles: {'painterly': 2, 'watercolor': 2, 'photo': 1, 'vintage_book': 2, 'stained_glass': 1, 'ukiyoe': 2}
- Palettes: {'cold_blue': 2, 'green': 2, 'warm': 3, 'night': 2, 'snow_white': 1} · Times: {'morning': 4, 'day': 2, 'night': 1, 'fog': 2, 'snow': 1}

## Reject from your phone

Comment on this PR with, e.g. `reject: id1, id2` to drop those pictures. **Merge = approve the rest.**

| preview | id (copy to reject) | title | style · palette · time | quality | AI | warmth |
|---|---|---|---|---|---|---|
| ❌ rejected —  <img src="site/previews/seasonal_snowy_forest_at_dusk_deep_blue_shadows__medium.webp" width="150"> | `seasonal_snowy_forest_at_dusk_deep_blue_shadows__medium` | Зимний лес в сумерках / Twilight Snowy Forest | painterly · cold_blue · morning | **medium** | 9/10 | -0.236 
| <img src="site/previews/seasonal_snowy_forest_at_dusk_deep_blue_shadows__high.webp" width="150"> | `seasonal_snowy_forest_at_dusk_deep_blue_shadows__high` | Сумерки в снежном лесу / Snowy Forest Dusk | painterly · cold_blue · morning | **high** | 9/10 | -0.211 |
| ❌ rejected —  <img src="site/previews/seasonal_snowy_town_square_with_a_lit_fir_tree_a__medium.webp" width="150"> | `seasonal_snowy_town_square_with_a_lit_fir_tree_a__medium` | Зимняя площадь / Winter Town Square | watercolor · green · day | **medium** | 10/10 | 0.009 
| <img src="site/previews/seasonal_snowy_town_square_with_a_lit_fir_tree_a__high.webp" width="150"> | `seasonal_snowy_town_square_with_a_lit_fir_tree_a__high` | Зимняя площадь / Winter Town Square | watercolor · green · day | **high** | 9/10 | 0.014 |
| <img src="site/previews/seasonal_frozen_lake_with_skaters_pale_winter_da__medium.webp" width="150"> | `seasonal_frozen_lake_with_skaters_pale_winter_da__medium` | Каток в старом городе / Old Town Ice Rink | photo · warm · night | **medium** | 9/10 | 0.257 |
| <img src="site/previews/seasonal_cosy_room_with_a_decorated_tree_seen_fr__medium.webp" width="150"> | `seasonal_cosy_room_with_a_decorated_tree_seen_fr__medium` | Уют у ёлки / Cozy Christmas Room | vintage_book · night · fog | **medium** | 10/10 | 0.004 |
| ❌ rejected —  <img src="site/previews/seasonal_cosy_room_with_a_decorated_tree_seen_fr__high.webp" width="150"> | `seasonal_cosy_room_with_a_decorated_tree_seen_fr__high` | Рождество у камина / Christmas by the Fire | vintage_book · night · fog | **high** | 9/10 | 0.066 
| ❌ rejected —  <img src="site/previews/seasonal_mountain_village_under_fresh_snow_cool__medium.webp" width="150"> | `seasonal_mountain_village_under_fresh_snow_cool__medium` | Снежная деревня / Snowbound Village | stained_glass · snow_white · snow | **medium** | 9/10 | -0.181 
| <img src="site/previews/seasonal_fireworks_over_a_snowy_river_deep_night__medium.webp" width="150"> | `seasonal_fireworks_over_a_snowy_river_deep_night__medium` | Фейерверк над рекой / Winter Fireworks | ukiyoe · warm · morning | **medium** | 9/10 | 0.302 |
| ❌ rejected —  <img src="site/previews/seasonal_fireworks_over_a_snowy_river_deep_night__high.webp" width="150"> | `seasonal_fireworks_over_a_snowy_river_deep_night__high` | Зимний фейерверк / Winter Fireworks | ukiyoe · warm · morning | **high** | 9/10 | 0.269 

## Auto-rejected (below quality threshold)

- `seasonal_mountain_village_under_fresh_snow_cool__high` — score 8/10: Dense stained-glass-like lines and varied textures make it excellent for puzzling.; Snowy mountain village and cool blue tones match the requested theme.; Large underwater cutaway with fish distracts from the village subject.; Snow-covered scenery is richly detailed with no large plain areas.
- `seasonal_frozen_lake_with_skaters_pale_winter_da__high` — score 9/10: batch too warm — diversity backstop
