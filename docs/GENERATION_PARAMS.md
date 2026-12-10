# SnapPuzzle — параметры генерации картинок (для внешнего анализа)

> Документ описывает **всё, что влияет на итоговую картинку** в конвейере
> `puzzle-content`: цепочку шагов, модель и её настройки, промпт креативного
> директора, все стили/палитры/правила, **полные итоговые промпты всех 8 картинок
> пилота PR #13**, промпт судьи и пороги метрик.
>
> Пояснения — по-русски. **Оригинальные тексты (английские промпты, правила,
> настройки) приведены дословно** в блоках кода — ничего не переведено и не
> сокращено. Ключей и секретов здесь нет: `OPENAI_API_KEY` читается только из
> переменной окружения в CI и нигде не логируется.
>
> Версия стилей: **recipe v2** (ветка PR #12 `content/styles-v2`). Пилот: **PR #13**,
> дата запуска 2026-12-10, модель `gpt-image-2.6-sunburst`, качество `high`,
> размер `1024x1536`, стоимость $0.3343.

---

## 0. Итог пилота #13 (кратко)

8 картинок, по одной на каждый стиль S1–S8. **4 приняты, 4 отклонены.** Все 4
отклонения — по флагу `ip` судьи: модель нарисовала машины, похожие на реальные
модели, хотя в промпте просили «вымышленную, без логотипов». 4 стиля без машин
прошли.

| # | стиль | id картинки | итог | почему |
|---|---|---|---|---|
| 1 | cinematic_photo | `cozy_fictional_unbranded_01` | ✗ отклонено | `ip`: машина похожа на Nissan 180SX/240SX |
| 2 | anime_scenic | `nature_snowy_mountain_01` | ✅ принято | score 9, assemble 9 |
| 3 | detailed_cartoon | `cozy_cosy_cluttered_01` | ✗ отклонено | `ip`: купе похоже на Ford Mustang |
| 4 | ukiyo_poster | `cities_fictional_unbranded_01` | ✗ отклонено | `ip`: купе похоже на реальную модель (+ флаг flat_zones) |
| 5 | epic_fantasy_paint | `fantasy_anubis_ornate_01` | ✅ принято | score 9, assemble 9 |
| 6 | synthwave_retro | `cities_neon_seaside_01` | ✗ отклонено | `ip`: машина похожа на DeLorean DMC-12 |
| 7 | popart_comic | `cities_lively_snowy_01` | ✅ принято | score 10, assemble 10 |
| 8 | layered_vector | `nature_majestic_stag_01` | ✅ принято | score 9, assemble 9 (судья распознал стиль как `vintage_book`) |

Метрики (локальная проверка «пазлируемости»; подробнее — раздел 6):

```
ПРИНЯТЫЕ
anime_scenic       score=9  assemble=9  sharp=516.5 flat=0.0 zones=8 twin=0.125 tone=0.369 dark=0.018  seen=anime_scenic
epic_fantasy_paint score=9  assemble=9  sharp=487.1 flat=0.0 zones=8 twin=0.188 tone=0.313 dark=0.063  seen=epic_fantasy_paint
popart_comic       score=10 assemble=10 sharp=744.2 flat=0.0 zones=8 twin=0.0   tone=0.179 dark=0.079  seen=popart_comic
layered_vector     score=9  assemble=9  sharp=501.6 flat=0.0 zones=8 twin=0.0   tone=0.294 dark=0.028  seen=vintage_book
ОТКЛОНЁННЫЕ
cinematic_photo    score=7  assemble=8  ip=True flat_zones=False sharp=395.5 flat=0.0 zones=8 twin=0.083 tone=0.302 dark=0.073
detailed_cartoon   score=7  assemble=9  ip=True flat_zones=False sharp=653.7 flat=0.0 zones=8 twin=0.0   tone=0.331 dark=0.042
ukiyo_poster       score=8  assemble=8  ip=True flat_zones=True  sharp=578.1 flat=0.0 zones=8 twin=0.042 tone=0.496 dark=0.033
synthwave_retro    score=7  assemble=8  ip=True flat_zones=False sharp=536.7 flat=0.0 zones=8 twin=0.146 tone=0.328 dark=0.039
```

---

## 1. Цепочка генерации по шагам

Оркестратор — `pipeline/run.py`. Полный поток для **обычной партии**:

1. **Календарь/тема** (`themes/calendar.yaml`). Определяется набор активных тем:
   либо принудительно заданные ключи (`--themes winter new_year`), либо по дате
   (сезон месяца + праздники, чьё окно покрывает дату). У темы есть `subjects` —
   список сюжетов-затравок и ключ категории приложения (`category`).
2. **Креативный директор** (`pipeline/creative_director.py`). Текстовая модель
   придумывает в ~3.5× больше идей, чем нужно картинок, и оценивает каждую по двум
   осям `wow` и `puzzle` (1–10). Лучшие не-дубликаты выбираются. (Раздел 3.)
3. **Сборка промпта** (`pipeline/prompts.py`, `build_batch`). Для каждой картинки
   собирается: сюжет + ракурс + стиль (ротация по весам) + палитра (ротация с
   лимитом «тёплых») + время суток + **базовый EN-блок** + **пазл-директива** +
   **негатив**. (Разделы 4–5.)
4. **Модель** (`pipeline/providers/openai_provider.py`). Позитив и негатив
   склеиваются в одну строку `"<позитив>\n\nAvoid: <негатив>."` и отправляются в
   OpenAI Images API. (Раздел 2.)
5. **Проверки**:
   - **Локальная «пазлируемость»** (`pipeline/puzzle_check.py`, без API): резкость,
     доля «плоских» ячеек, число цветовых зон, доля «близнецов», доминирующий тон,
     **доля тёмного**. Не прошла → картинка перегенерируется (до `QC_MAX_REGEN`
     раз) и может быть отклонена ещё до платного судьи.
   - **Судья-зрение** (`pipeline/quality_check.py`, модель-vision): ставит оценку,
     флаги (текст/логотип, `ip`, gore, коллаж, анатомия, плоские зоны), сезон,
     определяет стиль/палитру/время, пишет заголовок и теги. (Раздел 6.)
   - Непрошедшие → `pool/rejected/`. Тёплые сверх лимита → `pool/reserve/`.
6. **Запись**: принятые пишутся в `site/` (картинка + превью), сливаются в
   `site/catalog.json`, формируется `GALLERY.md` и `runs/<ts>/report.json`, затем
   бот открывает PR. **PR не мёржится автоматически** — отбор делает человек.

### Отличие пилота (режим `--styles`)

Пилот PR #13 запущен так: `python -m pipeline.run --styles cinematic_photo
anime_scenic detailed_cartoon ukiyo_poster epic_fantasy_paint synthwave_retro
popart_comic layered_vector --quality high` (в CI также `QC_MAX_REGEN=0`,
`--max-images 8`). В этом режиме (`pipeline/prompts.py`, `build_pilot`):

- **Креативный директор НЕ вызывается.** Сюжет каждой картинки берётся из поля
  `pilot_subject` соответствующего стиля в `styles.yaml` (см. раздел 5 — там для
  каждой из 8 картинок указан её «сюжет-затравка» вместо идеи директора).
- Делается ровно **одна картинка на стиль**, без регенераций (`QC_MAX_REGEN=0`).
- **Лимит тёплых палитр отключён** (`--no-warm-cap`), чтобы показать все 8 стилей.
- Палитра не подмешивается (все S1–S8 — `own_palette`), категория берётся из
  `pilot_theme` стиля (существующий ключ приложения, новые категории не вводятся).
- Ракурс и время суток назначаются ротацией по индексу (`i`): ракурс =
  `land_views[i % 5]`, время = `times[i % 4]` (списки — в разделе 4).

---

## 2. Модель и параметры вызова (`pipeline/config.py`)

```
IMAGE_PROVIDER = "openai"
IMAGE_MODEL    = "gpt-image-2.6-sunburst"   # Sunburst (detailed). Flare — дешевле/быстрее.
IMAGE_SIZE     = "1024x1536"                # портрет 2:3
IMAGE_QUALITY  = "high"                     # low | medium | high | xhigh | max
```

Доступные размеры (все нативные, без апскейла):

```
SIZE_STD   = "1024x1536"   # ~1.6 МП — по умолчанию, до ~100 деталей
SIZE_LARGE = "1536x2304"   # ~3.5 МП — для 150+ деталей
SIZE_MAX   = "2048x3072"   # ~6.3 МП — экспериментально (длинная сторона >2560)
```

Вызов модели (`providers/openai_provider.py`): Images API, ровно одна картинка.
Отдельного поля «negative» у API нет, поэтому негатив доклеивается к позитиву:

```python
full = f"{prompt}\n\nAvoid: {negative}."
client.images.generate(model=self.model, prompt=full, size=size,
                        quality=quality, n=1)
```

Стоимость считается **по факту** из `usage.output_tokens_details.image_tokens ×
ставку токена` (Sunburst/Flare = $30 / 1M токенов изображения). Таблица ниже —
только консервативная предоценка для бюджет-гварда (реальная цена ≈ $0.04/картинку
high):

```
PRICE_TABLE (USD, 1024x1536):
  sunburst low=0.03 medium=0.07 high=0.25 xhigh=0.45 max=0.70
  flare    medium=0.05 high=0.18
```

Жёсткие лимиты на запуск (при превышении — стоп): `MAX_COST_USD` (по умолчанию
3.0), `MAX_IMAGES` (12). В пилоте: `--max-cost 2.0 --max-images 8` (реально
потрачено $0.3343).

Проверки/идеи используют текстовую vision-модель:

```
QC_PROVIDER = "openai";  QC_MODEL = "gpt-6-luna"   # $0.1/$0.5 за 1M in/out
CD_MODEL    = "gpt-6-luna";  CD_OVERSAMPLE = 3.5    # идей на картинку
QC_MAX_REGEN = 1                                    # обычно 1 регенерация; в пилоте 0
```

---

## 3. Креативный директор — системный промпт и выбор сюжетов

Шаг ДО генерации (в пилоте не использовался — см. раздел 1). Модель `gpt-6-luna`
придумывает `max(n+2, round(n*3.5))` идей на `n` нужных картинок, оценивает каждую
по `wow` и `puzzle` (1–10), сортирует по среднему баллу, берёт лучшие не-дубликаты
(дедуп по первым 40 символам слага сюжета). Каждая идея: `subject` (одно
предложение-сцена), `theme` (ключ темы), `viewpoint`, `wow`, `puzzle`, `note`.

Системный промпт (`_SYSTEM`, дословно):

```
You are the creative director for a jigsaw-PUZZLE app. The look is striking 'wallpaper art': one strong focal subject with a clear silhouette, dramatic light, a saturated but limited palette, crisp graphic edges — epic and cinematic, not childish. Every idea is ONE single portrait scene, rich in varied small detail across the WHOLE frame.
Composition rules (recipe v2):
- A focal subject + a foreground framing element (branch, gate, column, leaves) + a background landmark (mountain, city, giant sun/moon).
- The sky is never empty (clouds, rays, birds, petals, stars) and is at most ~30% of the frame; dark zones at most ~25%. Night is fine WITH lights, neon and reflections.
- Repeating elements must VARY (different cats, windows, lanterns) so pieces aren't twins. A huge textured sun/moon disc and wet reflective surfaces are signature devices. No fog, haze, bokeh or blur.
Hard limits (App Store): NO text, letters, logos, brand names or badges. NO existing copyrighted characters, mascots or celebrity likenesses — ORIGINAL characters only (e.g. 'a young traveller with a lantern', never a named hero). Vehicles are FICTIONAL and unbranded ('a generic 1990s Japanese sports coupe, no logos'). Public-domain MYTHOLOGY is allowed (Anubis, dragons, kitsune, vikings, samurai, phoenixes). No blood, gore or horror (dark and dramatic is fine, scary is not).
Subject worlds to favour (map to the given theme keys, do NOT invent categories): Japan (temples, torii, sakura, red maple, Fuji, Kyoto streets); fictional cars & garages; myths & legends; funny animals (seen from below, close-up with a flower, crowds of cats/owls/penguins); neon rain-wet city; big sun/moon sunsets. In winter batches render these with snow and New Year lights. Favour unusual viewpoints (top-down, close-up, low angle) and a small delightful easter egg (a hidden cat). NEVER splice incompatible things together (e.g. a village AND an underwater scene).
```

Инструкция на вывод (`_ask_model`, дословно; `{n_ideas}`, `{theme_lines}`,
`{existing_titles}` подставляются):

```
Brainstorm {n_ideas} DISTINCT picture ideas for these themes:
{theme_lines}

Return STRICT JSON: {"ideas":[{"subject": one concrete scene in a short sentence, "theme": one of the theme keys above, "viewpoint": a short viewpoint phrase, "wow": 1-10, "puzzle": 1-10, "note": why it's good to assemble}]}. Avoid these existing titles: {existing_titles}.
```

---

## 4. Стили, базовый блок, негатив и правила (дословно)

### 4.1. Базовый EN-блок (добавляется в КАЖДЫЙ промпт)

`BASE_EN` (`pipeline/prompts.py`):

```
vertical 2:3 composition, one strong focal subject with a clear silhouette, placed in the lower or middle third, layered depth: detailed foreground framing element, rich midground, detailed background landmark; every area of the frame contains distinct shapes, textures and color variation; crisp sharp edges everywhere, deep focus, high micro-detail, dramatic directional light, saturated limited palette of 2–3 dominant colors plus one accent color, cinematic, wallpaper-quality, eye-catching.
```

Пазл-директива `PUZZLE_DIRECTIVE` (тоже в каждый промпт, после базового блока):

```
Crisp sharp focus, clean well-defined outlines, strong local contrast. At least 3-4 clearly different colour zones (not monochrome). 2-4 recognisable anchor objects the eye can latch onto. Distinct foreground, middle ground and background. Rich fine detail across the whole frame, many small distinguishable elements, no large empty or flat areas, no haze or blur. Sky, if any, is never empty (clouds, rays, birds, petals, stars) and is at most ~30% of the frame; dark zones are at most ~25% of the frame.
```

### 4.2. Негатив (добавляется в КАЖДЫЙ промпт как «Avoid: …»)

`NEGATIVE_BASE`:

```
no text, no letters, no words, no logos, no brand names, no badges, no license plate characters, no watermark, no signature, no existing copyrighted characters, no celebrity likeness, no blood, no gore, no horror, no fog, no haze, no mist, no blur, no bokeh, no depth-of-field blur, no large empty areas, no plain background, no vignette darkness, numbers, caption, frame, border, collage, split screen, UI, deformed hands, extra fingers, extra limbs, distorted faces, smoke, steam, bloom, glow, lens flare, soft focus, heavy falling snow over the scene, whiteout, washed out, low contrast, monochrome, single flat colour field
```

`NEGATIVE_WARM_ONLY` (доклеивается ТОЛЬКО если палитра не «тёплая» И стиль не
own_palette; для всех S1–S8 и в пилоте — НЕ добавляется):

```
oversaturated yellow, sunset, golden hour
```

### 4.3. Стили `style/styles.yaml` (тексты, веса, own_palette — дословно)

Все S1–S8 — `own_palette: true` (несут свою палитру; ротация палитр в них не
подмешивается). Вес `weight` = доля в ротации. Вес 0 = выключен (оставлен лишь
чтобы судья мог классифицировать старые картинки).

```yaml
# S1 — cinematic_photo  (weight 3, own_palette)
prompt: ultra-detailed cinematic photograph, shot on full-frame camera, 35mm lens, f/11 deep focus, golden hour or blue hour, vivid natural colors, crisp detail from foreground to background, glossy reflections, professional travel/automotive photography, realistic materials

# S2 — anime_scenic  (weight 3, own_palette)
prompt: high-quality anime background art, cel-shaded, clean line art, vibrant saturated colors, hand-painted detailed clouds, bright blue sky, dense detailed scenery, original characters only (seen from behind or small in frame), cinematic wide view, falling petals, sunlight

# S3 — detailed_cartoon  (weight 2, own_palette)
prompt: richly detailed cartoon illustration, clean bold outlines, bright cheerful colors, cozy cluttered scene packed with hundreds of distinct objects, every shelf and corner filled, playful but not childish, hidden-object game density

# S4 — ukiyo_poster  (weight 2, own_palette)
prompt: modern ukiyo-e inspired poster, Japanese woodblock print aesthetic, fine ink linework, cream textured paper, bold red accents, large flat red sun disc, detailed foliage and architecture, visible print texture, no text, no seals with characters

# S5 — epic_fantasy_paint  (weight 1, own_palette)
prompt: epic dark fantasy painting, dramatic rim lighting, ornate gold and turquoise details, intricate engraved armor and jewelry, glowing ember particles, mythological figure, painterly brushwork with sharp detail, rich textured background (temple, carvings, constellations), not a plain black background

# S6 — synthwave_retro  (weight 1, own_palette)
prompt: retro synthwave illustration, 1980s aesthetic, neon pink and purple, sunset gradient with layered detailed clouds, palm trees, glowing neon signs (no text, symbols only), wet reflective street, city skyline, flat vector shading with fine detail

# S7 — popart_comic  (weight 1, own_palette)
prompt: bold pop-art comic illustration, thick black ink lines, halftone dot shading, saturated complementary colors, screen-print texture, dynamic composition, original characters and scenes only

# S8 — layered_vector  (weight 1, own_palette)
prompt: geometric layered vector landscape poster, many overlapping mountain layers, faceted shapes, bold sunset palette, large sun disc with inner bands, majestic animal on a cliff, detailed pine forests, grain texture

# vintage_book  (weight 1, палитра РОТИРУЕТСЯ)
prompt: vintage mid-century children's book illustration, flat gouache shapes, bold defined outlines, limited but saturated ink palette, textured paper

# folk  (weight 1, палитра РОТИРУЕТСЯ)
prompt: bright folk-art ornamental style, symmetrical decorative patterns, bold saturated colours, crisp naive shapes with clear outlines

# painterly / watercolor / stained_glass  (weight 0 — выключены)
painterly:     detailed cosy painterly illustration, confident brushwork, strong local contrast, rich small details, storybook feel, clearly defined forms
watercolor:    watercolour painting with STRONG saturated washes and crisp dark ink linework, high contrast, clearly defined edges — not pale, not airy
stained_glass: high-contrast stained-glass mosaic, saturated jewel-tone glass panes, clear well-defined leading, strong colour separation, crisp geometric segmentation
```

### 4.4. Палитры (подмешиваются ТОЛЬКО в vintage_book / folk — дословно)

Строка палитры добавляется как `Palette: <prompt>.`. Для own_palette-стилей (все
S1–S8) эта строка НЕ добавляется. Правило лимита: в ротируемой партии не более
1/3 «тёплых» (`warm: true`); сверх лимита — в `pool/reserve/` (не отклоняется).
Категория `food` от лимита освобождена.

```yaml
cold_blue  (warm:false): cool blue palette, teal and slate tones, crisp cold light
green      (warm:false): fresh green palette, emerald and moss tones, natural daylight
pastel     (warm:false): soft pastel palette, muted pinks blues and mint, gentle even light
night      (warm:false): deep night palette, indigo and violet, moonlight and cool highlights
snow_white (warm:false): snowy high-key palette, whites and pale blue-greys, bright overcast
warm       (warm:true ): warm palette, amber and terracotta, soft warm light
```

### 4.5. Время суток (добавляется как `Lighting: <prompt>.` — дословно)

```yaml
morning: early morning, soft directional light, long cool shadows
day:     bright midday, clear even light
night:   night scene, crisp artificial or moon light, clear dark sky, no haze
snow:    fresh snow lying on the ground, clear crisp cold daylight, clean air (no falling-snow blur, no mist)
```

Примечание: `fog` намеренно НЕ является временем суток для генерации (туман/дымка
запрещены). `fog` остаётся лишь допустимым значением, которое может распознать
судья, если картинка «ушла в дымку».

### 4.6. Ракурсы (`viewpoints`, добавляется к сюжету — дословно)

```
wide establishing view
close-up detail composition
top-down / bird's-eye view
cosy interior looking out
low angle looking up
underwater view            # ТОЛЬКО для темы "sea"; в пилоте исключён
```

### 4.7. Правила сезона (в судье)

Тема задаёт ожидаемый сезон; сцена другого реального сезона отклоняется.

```
Ожидаемый сезон темы: winter/new_year/christmas → winter; spring/easter → spring;
                      summer → summer; autumn/halloween → autumn.
Запрет сезона: flowers → НЕ summer; food → НЕ summer.
Прочие темы/категории (nature, animals, cozy, cities, sea, fantasy, seasonal) —
без сезонного ограничения.
```

В пилоте все 8 картинок используют категории БЕЗ сезонного ограничения
(`cozy`, `nature`, `cities`, `fantasy`), поэтому судья не отклонял их по сезону.

### 4.8. Формула сборки позитивного промпта

```
{subject}, {viewpoint}. Style: {style.prompt}. [Palette: {palette.prompt}. ]Lighting: {time.prompt}. {BASE_EN} {PUZZLE_DIRECTIVE} Single scene, one picture, no collage.
```

(`[Palette: …]` опускается для own_palette-стилей.) Затем провайдер склеивает:
`{positive}\n\nAvoid: {negative}.`

---

## 5. Полные итоговые промпты всех 8 картинок пилота #13 (дословно)

Для каждой картинки: сюжет-затравка (в пилоте — вместо идеи креативного
директора), назначенные ракурс/время/категория, и **полная строка, реально
отправленная в модель** (позитив + `Avoid:` + негатив). Негатив одинаков у всех 8
(все own_palette), но приведён целиком в каждой для однозначности.

### Картинка 1 — `cinematic_photo` → `cozy_fictional_unbranded_01` (ОТКЛОНЕНО: ip)

- Сюжет-затравка (`pilot_subject`): *a fictional unbranded 1990s Japanese sports coupe on a wet cobbled street before a snow-dusted temple gate, a frozen lake and mountain beyond, paper lanterns and softly falling snow, glossy reflections on the wet stone*
- Ракурс: `wide establishing view` · Время: `morning` · Категория: `cozy`

```
a fictional unbranded 1990s Japanese sports coupe on a wet cobbled street before a snow-dusted temple gate, a frozen lake and mountain beyond, paper lanterns and softly falling snow, glossy reflections on the wet stone, wide establishing view. Style: ultra-detailed cinematic photograph, shot on full-frame camera, 35mm lens, f/11 deep focus, golden hour or blue hour, vivid natural colors, crisp detail from foreground to background, glossy reflections, professional travel/automotive photography, realistic materials. Lighting: early morning, soft directional light, long cool shadows. vertical 2:3 composition, one strong focal subject with a clear silhouette, placed in the lower or middle third, layered depth: detailed foreground framing element, rich midground, detailed background landmark; every area of the frame contains distinct shapes, textures and color variation; crisp sharp edges everywhere, deep focus, high micro-detail, dramatic directional light, saturated limited palette of 2–3 dominant colors plus one accent color, cinematic, wallpaper-quality, eye-catching. Crisp sharp focus, clean well-defined outlines, strong local contrast. At least 3-4 clearly different colour zones (not monochrome). 2-4 recognisable anchor objects the eye can latch onto. Distinct foreground, middle ground and background. Rich fine detail across the whole frame, many small distinguishable elements, no large empty or flat areas, no haze or blur. Sky, if any, is never empty (clouds, rays, birds, petals, stars) and is at most ~30% of the frame; dark zones are at most ~25% of the frame. Single scene, one picture, no collage.

Avoid: no text, no letters, no words, no logos, no brand names, no badges, no license plate characters, no watermark, no signature, no existing copyrighted characters, no celebrity likeness, no blood, no gore, no horror, no fog, no haze, no mist, no blur, no bokeh, no depth-of-field blur, no large empty areas, no plain background, no vignette darkness, numbers, caption, frame, border, collage, split screen, UI, deformed hands, extra fingers, extra limbs, distorted faces, smoke, steam, bloom, glow, lens flare, soft focus, heavy falling snow over the scene, whiteout, washed out, low contrast, monochrome, single flat colour field.
```

### Картинка 2 — `anime_scenic` → `nature_snowy_mountain_01` (ПРИНЯТО)

- Сюжет-затравка: *a snowy mountain village with a long stone staircase, a red shrine gate and lantern-lit wooden houses, tiny travellers seen from behind, bright cold sky*
- Ракурс: `close-up detail composition` · Время: `day` · Категория: `nature`

```
a snowy mountain village with a long stone staircase, a red shrine gate and lantern-lit wooden houses, tiny travellers seen from behind, bright cold sky, close-up detail composition. Style: high-quality anime background art, cel-shaded, clean line art, vibrant saturated colors, hand-painted detailed clouds, bright blue sky, dense detailed scenery, original characters only (seen from behind or small in frame), cinematic wide view, falling petals, sunlight. Lighting: bright midday, clear even light. vertical 2:3 composition, one strong focal subject with a clear silhouette, placed in the lower or middle third, layered depth: detailed foreground framing element, rich midground, detailed background landmark; every area of the frame contains distinct shapes, textures and color variation; crisp sharp edges everywhere, deep focus, high micro-detail, dramatic directional light, saturated limited palette of 2–3 dominant colors plus one accent color, cinematic, wallpaper-quality, eye-catching. Crisp sharp focus, clean well-defined outlines, strong local contrast. At least 3-4 clearly different colour zones (not monochrome). 2-4 recognisable anchor objects the eye can latch onto. Distinct foreground, middle ground and background. Rich fine detail across the whole frame, many small distinguishable elements, no large empty or flat areas, no haze or blur. Sky, if any, is never empty (clouds, rays, birds, petals, stars) and is at most ~30% of the frame; dark zones are at most ~25% of the frame. Single scene, one picture, no collage.

Avoid: no text, no letters, no words, no logos, no brand names, no badges, no license plate characters, no watermark, no signature, no existing copyrighted characters, no celebrity likeness, no blood, no gore, no horror, no fog, no haze, no mist, no blur, no bokeh, no depth-of-field blur, no large empty areas, no plain background, no vignette darkness, numbers, caption, frame, border, collage, split screen, UI, deformed hands, extra fingers, extra limbs, distorted faces, smoke, steam, bloom, glow, lens flare, soft focus, heavy falling snow over the scene, whiteout, washed out, low contrast, monochrome, single flat colour field.
```

### Картинка 3 — `detailed_cartoon` → `cozy_cosy_cluttered_01` (ОТКЛОНЕНО: ip)

- Сюжет-затравка: *a cosy cluttered winter tuning garage packed with tools, tyres, potted plants and fairy lights, a fictional unbranded coupe up on a lift, every shelf and corner filled with distinct objects*
- Ракурс: `top-down / bird's-eye view` · Время: `night` · Категория: `cozy`

```
a cosy cluttered winter tuning garage packed with tools, tyres, potted plants and fairy lights, a fictional unbranded coupe up on a lift, every shelf and corner filled with distinct objects, top-down / bird's-eye view. Style: richly detailed cartoon illustration, clean bold outlines, bright cheerful colors, cozy cluttered scene packed with hundreds of distinct objects, every shelf and corner filled, playful but not childish, hidden-object game density. Lighting: night scene, crisp artificial or moon light, clear dark sky, no haze. vertical 2:3 composition, one strong focal subject with a clear silhouette, placed in the lower or middle third, layered depth: detailed foreground framing element, rich midground, detailed background landmark; every area of the frame contains distinct shapes, textures and color variation; crisp sharp edges everywhere, deep focus, high micro-detail, dramatic directional light, saturated limited palette of 2–3 dominant colors plus one accent color, cinematic, wallpaper-quality, eye-catching. Crisp sharp focus, clean well-defined outlines, strong local contrast. At least 3-4 clearly different colour zones (not monochrome). 2-4 recognisable anchor objects the eye can latch onto. Distinct foreground, middle ground and background. Rich fine detail across the whole frame, many small distinguishable elements, no large empty or flat areas, no haze or blur. Sky, if any, is never empty (clouds, rays, birds, petals, stars) and is at most ~30% of the frame; dark zones are at most ~25% of the frame. Single scene, one picture, no collage.

Avoid: no text, no letters, no words, no logos, no brand names, no badges, no license plate characters, no watermark, no signature, no existing copyrighted characters, no celebrity likeness, no blood, no gore, no horror, no fog, no haze, no mist, no blur, no bokeh, no depth-of-field blur, no large empty areas, no plain background, no vignette darkness, numbers, caption, frame, border, collage, split screen, UI, deformed hands, extra fingers, extra limbs, distorted faces, smoke, steam, bloom, glow, lens flare, soft focus, heavy falling snow over the scene, whiteout, washed out, low contrast, monochrome, single flat colour field.
```

### Картинка 4 — `ukiyo_poster` → `cities_fictional_unbranded_01` (ОТКЛОНЕНО: ip, +flat_zones)

- Сюжет-затравка: *a fictional unbranded sports coupe beside a pagoda under a snow-laden red maple, a large flat red sun disc, cranes and curling clouds, cream textured paper*
- Ракурс: `cosy interior looking out` · Время: `snow` · Категория: `cities`

```
a fictional unbranded sports coupe beside a pagoda under a snow-laden red maple, a large flat red sun disc, cranes and curling clouds, cream textured paper, cosy interior looking out. Style: modern ukiyo-e inspired poster, Japanese woodblock print aesthetic, fine ink linework, cream textured paper, bold red accents, large flat red sun disc, detailed foliage and architecture, visible print texture, no text, no seals with characters. Lighting: fresh snow lying on the ground, clear crisp cold daylight, clean air (no falling-snow blur, no mist). vertical 2:3 composition, one strong focal subject with a clear silhouette, placed in the lower or middle third, layered depth: detailed foreground framing element, rich midground, detailed background landmark; every area of the frame contains distinct shapes, textures and color variation; crisp sharp edges everywhere, deep focus, high micro-detail, dramatic directional light, saturated limited palette of 2–3 dominant colors plus one accent color, cinematic, wallpaper-quality, eye-catching. Crisp sharp focus, clean well-defined outlines, strong local contrast. At least 3-4 clearly different colour zones (not monochrome). 2-4 recognisable anchor objects the eye can latch onto. Distinct foreground, middle ground and background. Rich fine detail across the whole frame, many small distinguishable elements, no large empty or flat areas, no haze or blur. Sky, if any, is never empty (clouds, rays, birds, petals, stars) and is at most ~30% of the frame; dark zones are at most ~25% of the frame. Single scene, one picture, no collage.

Avoid: no text, no letters, no words, no logos, no brand names, no badges, no license plate characters, no watermark, no signature, no existing copyrighted characters, no celebrity likeness, no blood, no gore, no horror, no fog, no haze, no mist, no blur, no bokeh, no depth-of-field blur, no large empty areas, no plain background, no vignette darkness, numbers, caption, frame, border, collage, split screen, UI, deformed hands, extra fingers, extra limbs, distorted faces, smoke, steam, bloom, glow, lens flare, soft focus, heavy falling snow over the scene, whiteout, washed out, low contrast, monochrome, single flat colour field.
```

### Картинка 5 — `epic_fantasy_paint` → `fantasy_anubis_ornate_01` (ПРИНЯТО)

- Сюжет-затравка: *Anubis in ornate gold and turquoise armour before a carved temple wall under a starry winter sky, glowing ember particles and fine frost on the stone*
- Ракурс: `low angle looking up` · Время: `morning` · Категория: `fantasy`

```
Anubis in ornate gold and turquoise armour before a carved temple wall under a starry winter sky, glowing ember particles and fine frost on the stone, low angle looking up. Style: epic dark fantasy painting, dramatic rim lighting, ornate gold and turquoise details, intricate engraved armor and jewelry, glowing ember particles, mythological figure, painterly brushwork with sharp detail, rich textured background (temple, carvings, constellations), not a plain black background. Lighting: early morning, soft directional light, long cool shadows. vertical 2:3 composition, one strong focal subject with a clear silhouette, placed in the lower or middle third, layered depth: detailed foreground framing element, rich midground, detailed background landmark; every area of the frame contains distinct shapes, textures and color variation; crisp sharp edges everywhere, deep focus, high micro-detail, dramatic directional light, saturated limited palette of 2–3 dominant colors plus one accent color, cinematic, wallpaper-quality, eye-catching. Crisp sharp focus, clean well-defined outlines, strong local contrast. At least 3-4 clearly different colour zones (not monochrome). 2-4 recognisable anchor objects the eye can latch onto. Distinct foreground, middle ground and background. Rich fine detail across the whole frame, many small distinguishable elements, no large empty or flat areas, no haze or blur. Sky, if any, is never empty (clouds, rays, birds, petals, stars) and is at most ~30% of the frame; dark zones are at most ~25% of the frame. Single scene, one picture, no collage.

Avoid: no text, no letters, no words, no logos, no brand names, no badges, no license plate characters, no watermark, no signature, no existing copyrighted characters, no celebrity likeness, no blood, no gore, no horror, no fog, no haze, no mist, no blur, no bokeh, no depth-of-field blur, no large empty areas, no plain background, no vignette darkness, numbers, caption, frame, border, collage, split screen, UI, deformed hands, extra fingers, extra limbs, distorted faces, smoke, steam, bloom, glow, lens flare, soft focus, heavy falling snow over the scene, whiteout, washed out, low contrast, monochrome, single flat colour field.
```

### Картинка 6 — `synthwave_retro` → `cities_neon_seaside_01` (ОТКЛОНЕНО: ip)

- Сюжет-затравка: *a neon seaside promenade in light snowfall at dusk, a fictional unbranded retro car, glowing symbol-only signs, a wet reflective street, layered pink and purple clouds, a ferris wheel on the skyline*
- Ракурс: `wide establishing view` · Время: `day` · Категория: `cities`

```
a neon seaside promenade in light snowfall at dusk, a fictional unbranded retro car, glowing symbol-only signs, a wet reflective street, layered pink and purple clouds, a ferris wheel on the skyline, wide establishing view. Style: retro synthwave illustration, 1980s aesthetic, neon pink and purple, sunset gradient with layered detailed clouds, palm trees, glowing neon signs (no text, symbols only), wet reflective street, city skyline, flat vector shading with fine detail. Lighting: bright midday, clear even light. vertical 2:3 composition, one strong focal subject with a clear silhouette, placed in the lower or middle third, layered depth: detailed foreground framing element, rich midground, detailed background landmark; every area of the frame contains distinct shapes, textures and color variation; crisp sharp edges everywhere, deep focus, high micro-detail, dramatic directional light, saturated limited palette of 2–3 dominant colors plus one accent color, cinematic, wallpaper-quality, eye-catching. Crisp sharp focus, clean well-defined outlines, strong local contrast. At least 3-4 clearly different colour zones (not monochrome). 2-4 recognisable anchor objects the eye can latch onto. Distinct foreground, middle ground and background. Rich fine detail across the whole frame, many small distinguishable elements, no large empty or flat areas, no haze or blur. Sky, if any, is never empty (clouds, rays, birds, petals, stars) and is at most ~30% of the frame; dark zones are at most ~25% of the frame. Single scene, one picture, no collage.

Avoid: no text, no letters, no words, no logos, no brand names, no badges, no license plate characters, no watermark, no signature, no existing copyrighted characters, no celebrity likeness, no blood, no gore, no horror, no fog, no haze, no mist, no blur, no bokeh, no depth-of-field blur, no large empty areas, no plain background, no vignette darkness, numbers, caption, frame, border, collage, split screen, UI, deformed hands, extra fingers, extra limbs, distorted faces, smoke, steam, bloom, glow, lens flare, soft focus, heavy falling snow over the scene, whiteout, washed out, low contrast, monochrome, single flat colour field.
```

### Картинка 7 — `popart_comic` → `cities_lively_snowy_01` (ПРИНЯТО)

- Сюжет-затравка: *a lively snowy big-city street corner at night, bright symbol-only neon signs, bundled-up crowds and market stalls, a detective cat in a scarf, halftone shading everywhere*
- Ракурс: `close-up detail composition` · Время: `night` · Категория: `cities`

```
a lively snowy big-city street corner at night, bright symbol-only neon signs, bundled-up crowds and market stalls, a detective cat in a scarf, halftone shading everywhere, close-up detail composition. Style: bold pop-art comic illustration, thick black ink lines, halftone dot shading, saturated complementary colors, screen-print texture, dynamic composition, original characters and scenes only. Lighting: night scene, crisp artificial or moon light, clear dark sky, no haze. vertical 2:3 composition, one strong focal subject with a clear silhouette, placed in the lower or middle third, layered depth: detailed foreground framing element, rich midground, detailed background landmark; every area of the frame contains distinct shapes, textures and color variation; crisp sharp edges everywhere, deep focus, high micro-detail, dramatic directional light, saturated limited palette of 2–3 dominant colors plus one accent color, cinematic, wallpaper-quality, eye-catching. Crisp sharp focus, clean well-defined outlines, strong local contrast. At least 3-4 clearly different colour zones (not monochrome). 2-4 recognisable anchor objects the eye can latch onto. Distinct foreground, middle ground and background. Rich fine detail across the whole frame, many small distinguishable elements, no large empty or flat areas, no haze or blur. Sky, if any, is never empty (clouds, rays, birds, petals, stars) and is at most ~30% of the frame; dark zones are at most ~25% of the frame. Single scene, one picture, no collage.

Avoid: no text, no letters, no words, no logos, no brand names, no badges, no license plate characters, no watermark, no signature, no existing copyrighted characters, no celebrity likeness, no blood, no gore, no horror, no fog, no haze, no mist, no blur, no bokeh, no depth-of-field blur, no large empty areas, no plain background, no vignette darkness, numbers, caption, frame, border, collage, split screen, UI, deformed hands, extra fingers, extra limbs, distorted faces, smoke, steam, bloom, glow, lens flare, soft focus, heavy falling snow over the scene, whiteout, washed out, low contrast, monochrome, single flat colour field.
```

### Картинка 8 — `layered_vector` → `nature_majestic_stag_01` (ПРИНЯТО; судья увидел `vintage_book`)

- Сюжет-затравка: *a majestic stag on a snowy cliff before many overlapping mountain layers, detailed pine forests and a large sun disc with inner bands, grain texture*
- Ракурс: `top-down / bird's-eye view` · Время: `snow` · Категория: `nature`

```
a majestic stag on a snowy cliff before many overlapping mountain layers, detailed pine forests and a large sun disc with inner bands, grain texture, top-down / bird's-eye view. Style: geometric layered vector landscape poster, many overlapping mountain layers, faceted shapes, bold sunset palette, large sun disc with inner bands, majestic animal on a cliff, detailed pine forests, grain texture. Lighting: fresh snow lying on the ground, clear crisp cold daylight, clean air (no falling-snow blur, no mist). vertical 2:3 composition, one strong focal subject with a clear silhouette, placed in the lower or middle third, layered depth: detailed foreground framing element, rich midground, detailed background landmark; every area of the frame contains distinct shapes, textures and color variation; crisp sharp edges everywhere, deep focus, high micro-detail, dramatic directional light, saturated limited palette of 2–3 dominant colors plus one accent color, cinematic, wallpaper-quality, eye-catching. Crisp sharp focus, clean well-defined outlines, strong local contrast. At least 3-4 clearly different colour zones (not monochrome). 2-4 recognisable anchor objects the eye can latch onto. Distinct foreground, middle ground and background. Rich fine detail across the whole frame, many small distinguishable elements, no large empty or flat areas, no haze or blur. Sky, if any, is never empty (clouds, rays, birds, petals, stars) and is at most ~30% of the frame; dark zones are at most ~25% of the frame. Single scene, one picture, no collage.

Avoid: no text, no letters, no words, no logos, no brand names, no badges, no license plate characters, no watermark, no signature, no existing copyrighted characters, no celebrity likeness, no blood, no gore, no horror, no fog, no haze, no mist, no blur, no bokeh, no depth-of-field blur, no large empty areas, no plain background, no vignette darkness, numbers, caption, frame, border, collage, split screen, UI, deformed hands, extra fingers, extra limbs, distorted faces, smoke, steam, bloom, glow, lens flare, soft focus, heavy falling snow over the scene, whiteout, washed out, low contrast, monochrome, single flat colour field.
```

---

## 6. Судья и пороги метрик

### 6.1. Локальная проверка «пазлируемости» (`pipeline/puzzle_check.py`, без API)

Выполняется ДО платного судьи. Картинка нормируется (длинная сторона 1200 px),
режется на сетку 8×6 = 48 ячеек. Метрики и пороги (`pipeline/config.py`):

```
sharpness      — дисперсия high-pass (резкость). Порог PUZZLE_MIN_SHARPNESS = 60 (ниже → слишком мягко/дымка → reject)
flat_fraction  — доля «плоских» ячеек (детализация < PUZZLE_CELL_FLAT_DETAIL=40). Порог PUZZLE_MAX_FLAT_FRACTION = 0.25 (выше → reject)
color_zones    — число цветовых зон (доля ≥ 6%). Порог PUZZLE_MIN_COLOR_ZONES = 3 (ниже → почти моно → reject)
twin_fraction  — доля ячеек, у которых есть «близнец» (RMS 8×8 < PUZZLE_TWIN_DIST=0.14). Порог PUZZLE_MAX_TWIN_FRACTION = 0.78 (выше → reject)
dominant_tone  — доля самого большого цветового семейства. Порог PUZZLE_MAX_DOMINANT_TONE = 0.80 (выше → reject)
dark_fraction  — доля почти-чёрных пикселей (V < 45). Порог PUZZLE_MAX_DARK_FRACTION = 0.25 — это ФЛАГ (в отчёт/галерею), НЕ reject
```

Если не прошла (reasons не пусты) — до `QC_MAX_REGEN` регенераций, иначе reject в
`pool/rejected/`. (В пилоте все 8 прошли локальную проверку; отклонения сделал
судья.)

### 6.2. Судья-зрение (`pipeline/quality_check.py`, модель `gpt-6-luna`)

На вход подаётся картинка с нарисованной поверх магентовой сеткой (6×4) — чтобы
судья мог указать ячейки с неразличимыми деталями.

Системный промпт судьи (`_SYSTEM`, дословно):

```
You rate images that will become JIGSAW PUZZLES shown in portrait 2:3. Criterion #1 is whether the picture is INTERESTING and feasible to ASSEMBLE: detail must be spread across the WHOLE frame with NO large flat/solid/hazy areas where pieces would be indistinguishable. A magenta grid is drawn over the image only to help you judge per-cell piece distinctness — ignore the grid lines themselves as picture content. These ship on the App Store, so also watch for intellectual-property and rating problems: any readable text/letters/numbers, logos, watermarks or brand badges; any recognisable EXISTING copyrighted character, mascot or celebrity likeness; a real identifiable car marque/model (unbranded fictional vehicles are fine); and blood, gore or horror. Mythology (Anubis, dragons, kitsune, vikings, samurai, phoenixes) and original characters are fine. Return STRICT JSON only.
```

Инструкция на вывод (`_instruction`, дословно; пример для картинки 1 — последняя
строка «Requested subject» меняется под каждый сюжет; строка о сезоне для
пилотных категорий — общий вариант «season actually depicted»):

```
Assess this image and return JSON with keys: score (integer 1-10 overall suitability as a detailed puzzle), assemble_interest (integer 0-10: how interesting AND feasible to piece together as a jigsaw — high only if detail covers the whole frame and pieces would be distinguishable), indistinct_zones (array of short strings naming regions/grid cells where pieces would be nearly identical, e.g. 'top sky', 'bottom water'; empty if none), reasons (array of short strings), flaws: {anatomy: bool (bad hands/paws/faces), text: bool (any letters/words/numbers/watermark/logo/brand badge visible), ip: bool (a recognisable existing copyrighted character, mascot or celebrity likeness, OR a real identifiable car marque/model; fictional unbranded vehicles and public-domain mythology are NOT ip), gore: bool (blood, gore or horror), collage: bool (collage/frame/split), flat_zones: bool (large plain/flat/hazy areas bad for a puzzle)}, style_match (0-10 vs requested style), theme_match (0-10 vs subject), title_ru (<=22 chars, no quotes), title_en (<=22 chars), tags (array of 5-8 lowercase english keywords), style (one of: cinematic_photo, anime_scenic, detailed_cartoon, ukiyo_poster, epic_fantasy_paint, synthwave_retro, popart_comic, layered_vector, vintage_book, folk), palette (one of: cold_blue, green, pastel, night, snow_white, warm), time_of_day (one of: morning, day, evening, night, fog, snow), season (one of: winter, spring, summer, autumn, none — the season actually depicted). Requested subject (for context only): '<сюжет этой картинки>'.
```

### 6.3. Правило приёма/отклонения (`passed()`) и пороги

Картинка **отклоняется**, если выполнено хотя бы одно:

```
flaws.text  == true   (любой текст/буквы/цифры/лого/вотермарк/бейдж)
flaws.ip    == true   (узнаваемый чужой персонаж/маскот/селебрити ИЛИ реальная марка/модель авто)
flaws.gore  == true   (кровь/жесть/хоррор)
flaws.collage == true (коллаж/рамка/сплит)
flaws.anatomy == true (плохие руки/лапы/лица)
flaws.flat_zones == true (большие плоские/дымчатые зоны)
season_mismatch == true (сцена другого реального сезона, чем ожидает тема)
assemble_interest < PUZZLE_MIN_ASSEMBLE_INTEREST (= 6)
score < QC_THRESHOLD (= 7)
```

Пороговые значения (`pipeline/config.py`):

```
QC_THRESHOLD = 7                     # итоговая оценка ниже → reject
PUZZLE_MIN_ASSEMBLE_INTEREST = 6     # «интересно собирать» ниже → reject
```

Примечание: `dark_fraction > 0.25` — это **флаг** (показывается в галерее как ⚠),
он НЕ отклоняет картинку. Жёстко отклоняется только настоящий хоррор (через
`flaws.gore`).

### 6.4. Главный вывод пилота для анализа

Все 4 отклонения — **`flaws.ip = true` на машинах**: несмотря на «fictional
unbranded … no logos» в сюжете и «no brand names/badges, no existing copyrighted
characters» в негативе, модель рисует машины, узнаваемые как реальные модели
(Nissan 180SX, Ford Mustang, реальное купе, DeLorean DMC-12), и судья их
корректно режет. Стили при этом отработали отлично — проблема только в
реалистичности силуэта авто. Возможные направления (для внешнего анализа):
усилить формулировку про машину («invent an original silhouette that resembles no
real production model; mix cues from several eras/makes»), либо оценивать «машинные»
стили на сюжетах без узнаваемых авто.
