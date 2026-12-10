# Batch review

- Images: **4** accepted, 4 auto-rejected.
- Run cost: **$0.334** (cap $2.00), provider `openai`, model `gpt-image-2.6-sunburst`.
- Warm palettes: **2/4** (cap 33%) — ⚠️ too warm.
- Styles: {'anime_scenic': 1, 'epic_fantasy_paint': 1, 'popart_comic': 1, 'vintage_book': 1}
- Palettes: {'cold_blue': 3, 'warm': 1} · Times: {'day': 1, 'evening': 2, 'night': 1}

## Reject from your phone

Comment on this PR with, e.g. `reject: id1, id2` to drop those pictures. **Merge = approve the rest.**

| preview | id (copy to reject) | title | style (asked→seen) · palette · time | quality | AI | assemble | puzzle (sharp·flat·zones·twin·tone·dark) | warmth |
|---|---|---|---|---|---|---|---|---|
| <img src="site/previews/nature_snowy_mountain_01.webp" width="150"> | `nature_snowy_mountain_01` | Лестница к храму / Stairs to the Shrine | anime_scenic · cold_blue · day | **high** | 9/10 | 9/10 | 516.5·0.0·8·0.125·0.369·0.018 | -0.008 |
| <img src="site/previews/fantasy_anubis_ornate_01.webp" width="150"> | `fantasy_anubis_ornate_01` | Анубис в зимнем храме / Anubis Frost Temple | epic_fantasy_paint · warm · evening | **high** | 9/10 | 9/10 | 487.1·0.0·8·0.188·0.313·0.063 | 0.113 |
| <img src="site/previews/cities_lively_snowy_01.webp" width="150"> | `cities_lively_snowy_01` | Кошачий сыщик / Snowy Cat Detective | popart_comic · cold_blue · night | **high** | 10/10 | 10/10 | 744.2·0.0·8·0.0·0.179·0.079 | 0.088 |
| <img src="site/previews/nature_majestic_stag_01.webp" width="150"> | `nature_majestic_stag_01` | Олень на закате / Stag at Sunset | layered_vector→vintage_book · cold_blue · evening | **high** | 9/10 | 9/10 | 501.6·0.0·8·0.0·0.294·0.028 | 0.045 |

## Auto-rejected (puzzle pre-check or vision judge)

Saved in `pool/rejected/` (not published) so you can review them.

- <img src="pool/rejected/previews/cozy_fictional_unbranded_01.webp" width="110"> `cozy_fictional_unbranded_01` — score 7/10: Rich architectural, foliage, snow, and reflection detail is distributed throughout the frame.; The car and temple gate create clear focal shapes that should be satisfying to assemble.; The car appears to resemble a real Nissan 180SX/240SX model.
- <img src="pool/rejected/previews/cozy_cosy_cluttered_01.webp" width="110"> `cozy_cosy_cluttered_01` — score 7/10: Dense, colorful detail and distinct objects cover nearly the entire frame.; The cozy winter garage and coupe on a lift closely match the requested subject.; The blue coupe strongly resembles a real Ford Mustang model, creating an intellectual-property concern.
- <img src="pool/rejected/previews/cities_fictional_unbranded_01.webp" width="110"> `cities_fictional_unbranded_01` — score 8/10: Rich detail and distinct shapes span the whole frame, making it engaging to assemble.; The large red sun is textured and crossed by branches, while the cream sky has cloud and crane details.; The coupe may be identifiable as a real production model.
- <img src="pool/rejected/previews/cities_neon_seaside_01.webp" width="110"> `cities_neon_seaside_01` — score 7/10: Rich detail and distinct shapes cover nearly the entire frame, making it engaging and feasible to assemble.; Neon storefronts, snowy foliage, skyline, waterfront, car, and reflective pavement offer varied visual clues.; The car strongly resembles a DeLorean DMC-12, a real identifiable model.
