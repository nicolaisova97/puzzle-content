# puzzle-content — SnapPuzzle picture pipeline

Generates **diverse, puzzle-friendly** pictures with AI, quality-checks them,
and publishes an app-format `catalog.json` + images to **GitHub Pages**. You
approve each weekly batch from a pull request — and can reject individual
pictures **from your phone**.

- Published catalogue → `https://nicolaisova97.github.io/puzzle-content/`
  (machine-readable: `.../catalog.json`, schema `snappuzzle.catalog/1`)
- Diversity is enforced (styles, palettes, times rotate; ≤ ⅓ warm; no default
  sunset/golden-hour). See `style/style_guide.md` and `style/styles.yaml`.
- Themes by month/holiday in `themes/calendar.yaml`.

## What *you* need to do

### 1. Add the OpenAI key (once)
Repo → **Settings → Secrets and variables → Actions → New repository secret**
- Name: `OPENAI_API_KEY`, Value: your key.
- (The pipeline reads it only from the environment — it's never printed, logged,
  or committed.)
- Optional knobs under **Variables** (not secrets): `MAX_COST_USD` (default 3),
  `MAX_IMAGES` (default 12), `IMAGE_QUALITY` (`low`/`medium`/`high`, default
  `medium`).

### 2. Enable Pages (once)
Repo → **Settings → Pages → Source: GitHub Actions.** (The `publish` workflow
deploys `site/` on every merge to `main`.)

### 3. Run a batch
- **Automatic:** every **Monday 07:00 UTC** the `Generate content batch` workflow
  runs for the current season/holiday and opens a PR.
- **Manual:** repo → **Actions → Generate content batch → Run workflow**, set
  *themes* (e.g. `winter new_year`), *count*, and *dry run* (leave **on** to test
  for free with stub images; turn **off** for real generation).

### 4. Approve / reject (from your phone)
Open the PR in the **GitHub mobile app**:
- Review **`GALLERY.md`** — thumbnails, titles, theme/style/palette/time, the AI
  score, and the measured "warmth".
- To drop pictures, **comment** on the PR: `reject: id1, id2` (copy the ids from
  the gallery). A bot removes them from the PR.
- **Merge = approved** → Pages publishes the rest.

### 5. Where to see costs
- Each run's **cost, image count, and per-image QC** are in the PR (and in
  `runs/<timestamp>/report.json`). A run **stops** if it would exceed the caps
  (`$3` / `12` images by default).
- Model & price: **`gpt-image-2.6-sunburst`**, `1024×1536`, default **`high`**
  quality ≈ **$0.04 / image** (measured from image-token usage; medium ≈ $0.034).
  A batch of 12 ≈ **$0.5**. The creative-director idea step + AI quality check
  (`gpt-6-luna`) add well under **$0.01 per run** total. Change quality via the
  `IMAGE_QUALITY` variable. (`gpt-image-1`/`1.5` are retired.)

## Run locally (optional, free)
```bash
pip install -r requirements.txt
python -m pipeline.run --count 6 --themes winter --dry-run
# → site/ (catalog.json, images/, previews/), GALLERY.md, runs/<ts>/report.json
```
Real generation locally needs `export OPENAI_API_KEY=...` and dropping `--dry-run`.

## Pluggable providers
`IMAGE_PROVIDER=openai` today. Stubs for `imagen` (Google) and `replicate` (Flux)
are in `pipeline/providers/` — add their keys later to A/B the same subjects.

## Layout
```
themes/calendar.yaml      themes by month + holiday
style/                    style_guide.md, styles.yaml (diversity), prompt_templates.md
catalog/existing_catalog.json   current app catalogue metadata (dedup only)
pipeline/                 config, providers/, prompts, generate, quality_check,
                          catalog_writer, gallery, reject, run
.github/workflows/        generate.yml, reject.yml, publish.yml
site/                     published by Pages (catalog.json + images + previews)
```
See `ASSETS_LICENSES.md` for licensing of the generated pictures.
