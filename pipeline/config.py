"""Central configuration: models, pricing, hard limits, thresholds.

Everything here can be overridden with environment variables so a run (local or
CI) can tune cost/quality without code changes. NO SECRETS live here — the
OpenAI key is read from the OPENAI_API_KEY env var only, never stored.
"""
from __future__ import annotations

import os

# ---- Image generation -------------------------------------------------------
IMAGE_PROVIDER = os.environ.get("IMAGE_PROVIDER", "openai")  # openai|imagen|replicate|stub
IMAGE_MODEL = os.environ.get("IMAGE_MODEL", "gpt-image-1")
IMAGE_SIZE = os.environ.get("IMAGE_SIZE", "1024x1536")  # portrait 2:3
IMAGE_QUALITY = os.environ.get("IMAGE_QUALITY", "medium")  # low|medium|high

# Per-image USD price, by (model, size, quality). Verify against OpenAI's pricing
# page; update here when it changes. Used ONLY for budgeting/estimates.
PRICE_TABLE = {
    ("gpt-image-1", "1024x1536", "low"): 0.016,
    ("gpt-image-1", "1024x1536", "medium"): 0.063,
    ("gpt-image-1", "1024x1536", "high"): 0.25,
    ("gpt-image-1", "1024x1024", "low"): 0.011,
    ("gpt-image-1", "1024x1024", "medium"): 0.042,
    ("gpt-image-1", "1024x1024", "high"): 0.167,
}


def price_per_image(model: str = IMAGE_MODEL, size: str = IMAGE_SIZE,
                    quality: str = IMAGE_QUALITY) -> float:
    """Best-effort per-image price; falls back to the medium 2:3 rate."""
    return PRICE_TABLE.get((model, size, quality),
                           PRICE_TABLE[("gpt-image-1", "1024x1536", "medium")])


# ---- Hard limits per run (STOP if exceeded) ---------------------------------
MAX_COST_USD = float(os.environ.get("MAX_COST_USD", "3.0"))
MAX_IMAGES = int(os.environ.get("MAX_IMAGES", "12"))

# ---- Quality check (vision) -------------------------------------------------
QC_PROVIDER = os.environ.get("QC_PROVIDER", "openai")
QC_MODEL = os.environ.get("QC_MODEL", "gpt-4o-mini")  # cheap vision model
QC_THRESHOLD = float(os.environ.get("QC_THRESHOLD", "7"))  # 1..10, below = reject
QC_MAX_REGEN = int(os.environ.get("QC_MAX_REGEN", "1"))  # regenerate at most once

# ---- Batch diversity --------------------------------------------------------
# At most this fraction of a batch may be a "warm" palette.
MAX_WARM_FRACTION = float(os.environ.get("MAX_WARM_FRACTION", str(1 / 3)))
# An image counts as "warm" if its mean warmth (R-B, normalised) exceeds this.
WARMTH_WARM_CUTOFF = float(os.environ.get("WARMTH_WARM_CUTOFF", "0.08"))

# ---- Output -----------------------------------------------------------------
FULL_FORMAT = os.environ.get("FULL_FORMAT", "webp")  # webp|jpg
PREVIEW_MAX = int(os.environ.get("PREVIEW_MAX", "640"))  # preview longest side px
CATALOG_LICENSE = "AI-generated (OpenAI)"

# ---- Repo layout ------------------------------------------------------------
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CATALOG_DIR = os.path.join(REPO_ROOT, "catalog")
STYLE_DIR = os.path.join(REPO_ROOT, "style")
THEME_DIR = os.path.join(REPO_ROOT, "themes")
SITE_DIR = os.path.join(REPO_ROOT, "site")  # GitHub Pages publish root
RUNS_DIR = os.path.join(REPO_ROOT, "runs")  # per-run images, previews, reports
EXISTING_CATALOG = os.path.join(CATALOG_DIR, "existing_catalog.json")
