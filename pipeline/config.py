"""Central configuration: models, pricing, hard limits, thresholds.

Everything here can be overridden with environment variables so a run (local or
CI) can tune cost/quality without code changes. NO SECRETS live here — the
OpenAI key is read from the OPENAI_API_KEY env var only, never stored.
"""
from __future__ import annotations

import os

# ---- Image generation -------------------------------------------------------
IMAGE_PROVIDER = os.environ.get("IMAGE_PROVIDER", "openai")  # openai|imagen|replicate|stub
# gpt-image-1 / 1.5 are retired; GPT-Image-2.6 Sunburst (detailed) is the current
# recommended model. Flare is the faster/cheaper sibling.
IMAGE_MODEL = os.environ.get("IMAGE_MODEL", "gpt-image-2.6-sunburst")
IMAGE_SIZE = os.environ.get("IMAGE_SIZE", "1024x1536")  # portrait 2:3
IMAGE_QUALITY = os.environ.get("IMAGE_QUALITY", "high")  # low|medium|high|xhigh|max

# gpt-image-2.6 accepts ARBITRARY WxH (both divisible by 16, aspect 1:3..3:1,
# long edge <=3840 / <=8.29M px; a long edge >2560 is "experimental"). Larger
# portrait sizes are native, so NO upscaling is needed for bigger puzzles:
#   SIZE_STD   1024x1536 (~1.6MP) — default, fine up to ~100 pieces
#   SIZE_LARGE 1536x2304 (~3.5MP) — non-experimental, for 150+ piece puzzles
#   SIZE_MAX   2048x3072 (~6.3MP) — experimental (long edge >2560)
SIZE_STD = "1024x1536"
SIZE_LARGE = "1536x2304"
SIZE_MAX = "2048x3072"

# GPT-Image-2.6 bills per IMAGE OUTPUT TOKEN ($30 / 1M for sunburst & flare); the
# real cost is computed from usage.output_tokens_details.image_tokens on each
# response. OpenAI does not publish a flat per-image price, so the table below is
# a CONSERVATIVE (deliberately high) estimate used only for the pre-call budget
# guard — the recorded cost is the measured one.
OUTPUT_TOKEN_PRICE = {  # USD per 1M image output tokens
    "gpt-image-2.6-sunburst": 30.0,
    "gpt-image-2.6-flare": 30.0,
}

# Conservative per-image guard estimates (1024x1536). Real cost is measured.
PRICE_TABLE = {
    ("gpt-image-2.6-sunburst", "1024x1536", "low"): 0.03,
    ("gpt-image-2.6-sunburst", "1024x1536", "medium"): 0.07,
    ("gpt-image-2.6-sunburst", "1024x1536", "high"): 0.25,
    ("gpt-image-2.6-sunburst", "1024x1536", "xhigh"): 0.45,
    ("gpt-image-2.6-sunburst", "1024x1536", "max"): 0.70,
    ("gpt-image-2.6-flare", "1024x1536", "medium"): 0.05,
    ("gpt-image-2.6-flare", "1024x1536", "high"): 0.18,
}


def output_token_rate(model: str) -> float:
    """USD per single image output token for `model` (0 if unknown)."""
    return OUTPUT_TOKEN_PRICE.get(model, 30.0) / 1_000_000.0


def price_per_image(model: str = IMAGE_MODEL, size: str = IMAGE_SIZE,
                    quality: str = IMAGE_QUALITY) -> float:
    """Conservative per-image guard estimate; falls back to the high 2:3 rate."""
    return PRICE_TABLE.get((model, size, quality),
                           PRICE_TABLE[("gpt-image-2.6-sunburst", "1024x1536", "high")])


# ---- Hard limits per run (STOP if exceeded) ---------------------------------
MAX_COST_USD = float(os.environ.get("MAX_COST_USD", "3.0"))
MAX_IMAGES = int(os.environ.get("MAX_IMAGES", "12"))

# ---- Quality check (vision) -------------------------------------------------
QC_PROVIDER = os.environ.get("QC_PROVIDER", "openai")
# gpt-6-luna: current cheapest vision-capable model ($0.1/$0.5 per 1M in/out).
QC_MODEL = os.environ.get("QC_MODEL", "gpt-6-luna")
QC_IN_PRICE = 0.10 / 1_000_000   # USD per input token
QC_OUT_PRICE = 0.50 / 1_000_000  # USD per output token
QC_THRESHOLD = float(os.environ.get("QC_THRESHOLD", "7"))  # 1..10, below = reject
# Recipe v3.1++ SOFTER JUDGE: a calm-but-fine picture no longer rejects on score
# alone — a low score lowers max_pieces instead. Only an image AT OR BELOW this
# score is treated as obvious junk and hard-rejected.
QC_REJECT_SCORE = float(os.environ.get("QC_REJECT_SCORE", "3"))  # <=, hard reject
# Max-pieces tiers the puzzle can be sold at (48 small .. 500 expert). A "soft"
# puzzle-ability problem (twin halves / flat / dominant tone) caps the piece
# count at one of these rather than rejecting the picture.
VALID_MAX_PIECES = (48, 96, 150, 280, 500)

# ---- Puzzle-ability (cheap LOCAL pre-check, no API) -------------------------
# Criterion #1: a picture must be INTERESTING TO ASSEMBLE. puzzle_check.py runs
# before the paid vision judge and rejects blurry/hazy images and ones with big
# flat/monochrome zones. The frame is cut into a ROWS x COLS grid (48 ~ a small
# puzzle); a cell with Laplacian variance below CELL_FLAT_DETAIL is "flat".
# Thresholds are relative scores calibrated on real PR #3/#4 batches.
PUZZLE_GRID_ROWS = int(os.environ.get("PUZZLE_GRID_ROWS", "8"))
PUZZLE_GRID_COLS = int(os.environ.get("PUZZLE_GRID_COLS", "6"))
# Recipe v3.1: a FINER twin grid (12x16 = 192 cells, a ~150-piece puzzle) run
# ALONGSIDE the 48-cell grid. Reported in the run report + gallery only to
# collect data; it never rejects a picture.
PUZZLE_FINE_GRID_ROWS = int(os.environ.get("PUZZLE_FINE_GRID_ROWS", "16"))
PUZZLE_FINE_GRID_COLS = int(os.environ.get("PUZZLE_FINE_GRID_COLS", "12"))
PUZZLE_MIN_SHARPNESS = float(os.environ.get("PUZZLE_MIN_SHARPNESS", "60"))
PUZZLE_CELL_FLAT_DETAIL = float(os.environ.get("PUZZLE_CELL_FLAT_DETAIL", "40"))
PUZZLE_MAX_FLAT_FRACTION = float(os.environ.get("PUZZLE_MAX_FLAT_FRACTION", "0.25"))
PUZZLE_MIN_COLOR_ZONES = int(os.environ.get("PUZZLE_MIN_COLOR_ZONES", "3"))
# "Pieces look alike" check (the real failure mode: detailed but repetitive —
# a lilac pattern next to a lilac pattern). Two cells are near-twins if their
# 8x8 thumbnails are within TWIN_DIST (RMS per-channel, 0..1); reject if too many
# cells have a near-twin, OR one colour family dominates the frame.
PUZZLE_TWIN_DIST = float(os.environ.get("PUZZLE_TWIN_DIST", "0.14"))
PUZZLE_MAX_TWIN_FRACTION = float(os.environ.get("PUZZLE_MAX_TWIN_FRACTION", "0.78"))
PUZZLE_MAX_DOMINANT_TONE = float(os.environ.get("PUZZLE_MAX_DOMINANT_TONE", "0.80"))
# Recipe v2: dark zones should be <=25% of the frame. This is a FLAG (surfaced in
# the report + gallery), NOT an auto-reject — "cool dark wallpaper" is allowed in
# moderation; the judge still rejects true horror.
PUZZLE_MAX_DARK_FRACTION = float(os.environ.get("PUZZLE_MAX_DARK_FRACTION", "0.25"))
# The vision judge is shown the image with this grid overlaid so it can point at
# cells whose pieces would be indistinguishable.
JUDGE_GRID_ROWS = int(os.environ.get("JUDGE_GRID_ROWS", "6"))
JUDGE_GRID_COLS = int(os.environ.get("JUDGE_GRID_COLS", "4"))
PUZZLE_MIN_ASSEMBLE_INTEREST = float(
    os.environ.get("PUZZLE_MIN_ASSEMBLE_INTEREST", "6"))  # judge 0-10, below=reject

# ---- Creative director (idea step before generation) ------------------------
CREATIVE_DIRECTOR = os.environ.get("CREATIVE_DIRECTOR", "1") not in ("0", "false")
CD_MODEL = os.environ.get("CD_MODEL", "gpt-6-luna")  # text model for ideas
CD_OVERSAMPLE = float(os.environ.get("CD_OVERSAMPLE", "3.5"))  # ideas per picture
QC_MAX_REGEN = int(os.environ.get("QC_MAX_REGEN", "1"))  # regenerate at most once

# ---- Batch diversity --------------------------------------------------------
# At most this fraction of a batch may be a "warm" palette.
MAX_WARM_FRACTION = float(os.environ.get("MAX_WARM_FRACTION", str(1 / 3)))
# An image counts as "warm" if its mean warmth (R-B, normalised) exceeds this.
WARMTH_WARM_CUTOFF = float(os.environ.get("WARMTH_WARM_CUTOFF", "0.08"))
# Warm pictures beyond the cap are NOT rejected — they go to a reserve (not
# published) for manual selection. Pictures in these categories are meant to be
# warm (e.g. food / "Еда и уют") and are exempt from the warm cap entirely.
WARM_CAP_EXEMPT_CATEGORIES = set(
    os.environ.get("WARM_CAP_EXEMPT_CATEGORIES", "food").split())

# ---- Output -----------------------------------------------------------------
FULL_FORMAT = os.environ.get("FULL_FORMAT", "webp")  # webp|jpg
PREVIEW_MAX = int(os.environ.get("PREVIEW_MAX", "640"))  # preview longest side px
CATALOG_LICENSE = "AI-generated (OpenAI)"
CATALOG_SOURCE = f"AI (OpenAI {IMAGE_MODEL})"

# ---- Repo layout ------------------------------------------------------------
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CATALOG_DIR = os.path.join(REPO_ROOT, "catalog")
STYLE_DIR = os.path.join(REPO_ROOT, "style")
THEME_DIR = os.path.join(REPO_ROOT, "themes")
SITE_DIR = os.path.join(REPO_ROOT, "site")  # GitHub Pages publish root
RUNS_DIR = os.path.join(REPO_ROOT, "runs")  # per-run images, previews, reports
EXISTING_CATALOG = os.path.join(CATALOG_DIR, "existing_catalog.json")
# Held-but-not-published pictures (never deployed — Pages only serves site/):
RESERVE_DIR = os.path.join(REPO_ROOT, "pool", "reserve")    # warm-over-cap, keep
REJECTED_DIR = os.path.join(REPO_ROOT, "pool", "rejected")  # failed QC/puzzle gate
