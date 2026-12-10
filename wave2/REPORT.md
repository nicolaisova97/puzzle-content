# Wave-2 — обзор партии (60 сюжетов)

**Расход (сохранённое): $2.4226** / лимит $6 · модель gpt-image-2.6-sunburst, high, 1024×1536.
Плюс один упавший прогон (#14) потерял ~$0.5–1.5 (safety-краш до фикса) — суммарно ~$3–4, в пределах $6.

**Итог: принято 47 · резерв (тёплые) 7 · отклонено 6 = 60.** Платных 9/47 ≈ 19% (120/150), isPro=false.

**НЕ опубликовано** — жду твоего решения, что публиковать. Полная галерея со всеми 60 (вердикты, причины, резерв и отклонённые) — в `wave2/review.html` (скачай и открой).

## Принято по категориям (47)

pets 7 · myths 6 · space 6 · japan 5 · transport 4 · travel 4 · future 3 · art 2 · animals 2 · workshops 2 · food 2 · flowers 2 · cozy 1 · sea 1

## Отклонено (6) — жёсткие причины

- `transport_completely_origi_01` — text, flat_zones
- `travel_washed_mediterranea_01` — collage
- `art_dutch_golden_01` — provider_refused
- `art_original_post_01` — provider_refused
- `future_neon_night_01` — text
- `sea_bustling_fishing_01` — collage

## Резерв (7, тёплые сверх лимита — не публикуются по умолчанию)

- `wildlife_crowded_tropical_01` (warm 0.156)
- `transport_invented_ornate_01` (warm 0.138)
- `art_original_impressionist_01` (warm 0.085)
- `travel_moroccan_inspired_01` (warm 0.129)
- `japan_steaming_outdoor_01` (warm 0.115)
- `transport_fictional_road_01` (warm 0.085)
- `transport_original_steam_01` (warm 0.084)

## Где лежат полноразмерные картинки (для публикации после обзора)

- Пробник 12: ветка `content/20261210-154933-48582774420`
- Основной 48: ветка `content/20261210-171125-48593119123`

## Заметки

- 2 арт-сюжета (голландский натюрморт, пост-импрессионизм) OpenAI ложно отклонил по safety — теперь это не роняет прогон, кадр просто пропущен. При желании перегенерирую (с твоего разрешения).
- Пины стилей сработали: укиё-э, живопись, ар-нуво, витраж, фото.
