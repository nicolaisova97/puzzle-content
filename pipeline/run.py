"""Orchestrator: build a diverse batch → generate → QC (+1 regen) → enforce
diversity → write images/previews, merge catalog.json, render GALLERY.md + report.

    python -m pipeline.run --count 6 --themes winter --dry-run

In --dry-run nothing hits an API: stub images + stub assessments exercise the
whole pipeline (PR → reject → merge → Pages) for free.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import os

from . import catalog_writer, config, gallery, pricing, puzzle_check
from .generate import Budget, BudgetExceeded, generate_image
from .providers import ProviderRefused
from .prompts import build_batch, build_pilot
from .providers import get_provider
from .quality_check import assess, passed
from .utils import encode_full, encode_preview, load_image, warmth


def _write(path: str, data: bytes):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)


def _existing_titles() -> list[str]:
    """EN titles the creative director must not duplicate: the app catalogue
    plus whatever is already published (site/catalog.json)."""
    titles: list[str] = []
    for path in (config.EXISTING_CATALOG,
                 os.path.join(config.SITE_DIR, "catalog.json")):
        try:
            d = json.load(open(path, encoding="utf-8"))
            titles += [it["title"]["en"] for it in d.get("items", [])]
        except Exception:
            pass
    return titles


def _load_subjects(path: str):
    """Load a curated idea list (YAML) for a targeted pilot: each item has a
    `subject` and optional theme/composition_profile/viewpoint/lighting/weather/
    world/palette_family. Returns Idea objects (all marked chosen) that feed the
    normal pipeline in place of the creative-director brainstorm."""
    import yaml
    from . import creative_director as cd
    with open(path, encoding="utf-8") as f:
        raw = yaml.safe_load(f) or []
    ideas = []
    for d in raw:
        it = cd.Idea(
            subject=str(d["subject"]).strip(),
            theme=str(d.get("theme", "winter")),
            category="", viewpoint=(d.get("viewpoint") or None),
            wow=int(d.get("wow", 8)), puzzle=int(d.get("puzzle", 8)),
            note=str(d.get("note", "curated pilot subject")),
            composition_profile=str(d.get("composition_profile", "")).strip(),
            lighting=str(d.get("lighting", "")).strip(),
            weather=str(d.get("weather", "")).strip(),
            dominant_colors=[str(c).lower() for c in d.get("dominant_colors", [])],
            motifs=[str(m).lower() for m in d.get("motifs", [])],
            palette_family=str(d.get("palette_family", "")).strip().lower(),
            world=str(d.get("world", "")).strip().lower())
        it.chosen = True
        it.style_key = str(d.get("style", "")).strip()  # optional style pin
        ideas.append(it)
    return ideas


def _enforce_diversity(accepted: list[dict]) -> tuple[list[dict], list[dict]]:
    """Measured-warmth backstop → RESERVE (never reject). If more than the cap came
    out warm, the warmest extras are moved to a reserve (not published) for manual
    selection instead of being discarded. Pictures in a WARM_CAP_EXEMPT category
    (e.g. food / "Еда и уют", which is meant to be warm) are never counted toward
    the cap and never reserved. Returns (kept, reserved)."""
    exempt = config.WARM_CAP_EXEMPT_CATEGORIES
    allowed = int(math.floor(len(accepted) * config.MAX_WARM_FRACTION))
    warm = sorted(
        (e for e in accepted
         if e.get("warmth", 0) > config.WARMTH_WARM_CUTOFF
         and e.get("category") not in exempt),
        key=lambda e: e["warmth"], reverse=True)
    reserved = warm[allowed:]
    reserved_ids = {e["id"] for e in reserved}
    kept = [e for e in accepted if e["id"] not in reserved_ids]
    return kept, reserved


def _reserve_files(site: str, entry: dict) -> None:
    """Move an entry's already-written image + preview out of the published tree
    (site/) into pool/reserve/, and record the reserve preview path for the
    gallery. The picture is NOT added to catalog.json."""
    import shutil
    for key in ("full", "thumb"):
        rel = entry["files"][key]            # e.g. images/<id>.webp
        src = os.path.join(site, rel)
        dst = os.path.join(config.RESERVE_DIR, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if os.path.exists(src):
            shutil.move(src, dst)
    entry["_reserve_thumb"] = os.path.join(
        "pool/reserve", entry["files"]["thumb"]).replace(os.sep, "/")


def _save_rejected(eid: str, res) -> str | None:
    """Write a rejected picture (full + preview) to pool/rejected/ so it can be
    reviewed. These are NOT published (Pages serves only site/). Returns the
    preview path (repo-relative) for the gallery, or None if there is no image."""
    if res is None or not getattr(res, "image_bytes", None):
        return None
    img = load_image(res.image_bytes)
    full_bytes, ext = encode_full(img)
    _write(os.path.join(config.REJECTED_DIR, "images", f"{eid}.{ext}"), full_bytes)
    thumb_rel = f"previews/{eid}.webp"
    _write(os.path.join(config.REJECTED_DIR, thumb_rel), encode_preview(img))
    return f"pool/rejected/{thumb_rel}"


def run(args) -> dict:
    provider = get_provider(args.provider, dry_run=args.dry_run)
    if not args.dry_run and not provider.available():
        # No key yet (e.g. a scheduled run before the secret is added): skip
        # cleanly instead of failing the workflow.
        print(json.dumps({"skipped": f"no API key for provider {provider.key!r}"}))
        return {"skipped": True}

    when = dt.date.fromisoformat(args.date) if args.date else dt.date.today()
    budget = Budget(max_cost_usd=args.max_cost, max_images=args.max_images)

    # Style pilot: one picture per style (--styles S1 S2 ...). No creative
    # director, no compare, no warm cap — show every style once.
    pilot = bool(args.styles)
    cd_ideas = []
    if pilot:
        specs = build_pilot(args.styles, when=when, seed=args.seed)
        jobs = [(s, args.quality, s.pid) for s in specs]
    else:
        compare = ([q.strip() for q in args.compare.split(",")]
                   if args.compare else None)
        n_subjects = max(1, args.count // len(compare)) if compare else args.count

        # Creative-director step: brainstorm ~3-4x ideas, score (wow + puzzle),
        # pick the best n_subjects. Disabled with --no-ideas or CREATIVE_DIRECTOR=0.
        # --subjects-file bypasses the brainstorm with a CURATED idea list (still
        # the full normal pipeline: build_batch → judge → pricing → warm cap),
        # used for a targeted pilot of specific worlds.
        ideas = None
        if args.subjects_file:
            cd_ideas = _load_subjects(args.subjects_file)
            n_subjects = len(cd_ideas)
            ideas = cd_ideas
        elif config.CREATIVE_DIRECTOR and not args.no_ideas:
            from . import creative_director as cd
            from .prompts import active_themes, load_calendar
            themes = active_themes(load_calendar(), when, args.themes)
            cd_ideas = cd.brainstorm(themes, n_subjects, _existing_titles(),
                                     dry_run=args.dry_run, seed=args.seed)
            ideas = cd.chosen(cd_ideas)

        specs = build_batch(n_subjects, forced_themes=args.themes, when=when,
                            seed=args.seed, ideas=ideas)
        # (spec, quality, entry_id). --compare pairs each subject at each quality
        # with a short _m/_h suffix (ids stay <=32); pairs share one title.
        if compare:
            jobs = [(s, q, f"{s.pid}_{q[0]}") for s in specs for q in compare]
        else:
            jobs = [(s, args.quality, s.pid) for s in specs]

    site = args.out
    accepted: list[dict] = []
    rejected: list[dict] = []
    subject_title: dict[str, tuple] = {}  # one title/tags per subject (pair)
    qc_in = qc_out = 0
    stopped = None

    for spec, quality, eid in jobs:
        attempts = 1 + config.QC_MAX_REGEN
        res = qc = pz = None
        try:
            for attempt in range(attempts):
                res = generate_image(provider, spec, budget, quality=quality,
                                     size=args.size)
                # Cheap LOCAL puzzle-ability gate FIRST (no API spend): reject
                # blurry/hazy/flat frames before paying the vision judge.
                pz = puzzle_check.assess_puzzle(res.image_bytes,
                                                dry_run=args.dry_run)
                if not pz["ok"]:
                    qc = None
                    if attempt < attempts - 1:
                        continue  # regenerate; skip the paid QC for this try
                    break
                qc = assess(res.image_bytes, spec, dry_run=args.dry_run)
                qc_in += qc.get("qc_in", 0); qc_out += qc.get("qc_out", 0)
                if passed(qc):
                    break
        except BudgetExceeded as e:
            stopped = str(e)
            break
        except ProviderRefused as e:
            # The provider declined THIS prompt (e.g. an OpenAI safety 400, often
            # a false positive). Skip the subject and keep going — never crash the
            # whole batch over one image. No cost was charged for a refused call.
            reason = str(e).split(". If you believe")[0][:200]
            rejected.append({"id": eid, "puzzle": None, "thumb": None,
                             "requested_style": spec.style["key"],
                             "profile": getattr(spec, "composition_profile", ""),
                             "viewpoint": spec.viewpoint,
                             "qc": {"score": None,
                                    "reasons": ["provider refused (safety): " + reason],
                                    "flaws": {"provider_refused": True}}})
            continue
        except Exception as e:  # noqa: BLE001
            # ANY other failure (network, provider 5xx, a bug): do NOT lose the
            # pictures already generated. Stop the loop, record why, and fall
            # through to write the catalogue/report/gallery for what we have.
            stopped = f"unexpected error ({type(e).__name__}): {e}"[:200]
            break

        if pz is None or not pz["ok"]:
            rejected.append({"id": eid, "puzzle": pz, "thumb": _save_rejected(eid, res),
                             "requested_style": spec.style["key"],
                             "profile": getattr(spec, "composition_profile", ""),
                             "viewpoint": spec.viewpoint, "qc": {
                "score": None, "reasons":
                ["puzzle pre-check: " + "; ".join(pz["reasons"])] if pz
                else ["no image"]}})
            continue
        if qc is None or not passed(qc):
            rejected.append({"id": eid, "puzzle": pz, "thumb": _save_rejected(eid, res),
                             "requested_style": spec.style["key"],
                             "profile": getattr(spec, "composition_profile", ""),
                             "viewpoint": spec.viewpoint,
                             "qc": qc or {"score": None, "reasons": ["rejected"]}})
            continue

        # One title per subject: the first accepted variant sets it; its pair
        # (medium/high of the same subject) reuses it.
        if spec.pid in subject_title:
            tr, te, tg = subject_title[spec.pid]
            qc = {**qc, "title_ru": tr, "title_en": te, "tags": tg}
        else:
            subject_title[spec.pid] = (qc["title_ru"], qc["title_en"], qc["tags"])

        # SOFTER JUDGE (v3.1++): final max_pieces is the LOWER of the judge's call
        # and the tier the local puzzle metrics (twin/flat/dominant tone) support.
        cap = pz.get("pieces_cap", 500)
        jp = int(qc.get("max_pieces", 150))
        if cap < jp:
            qc = {**qc, "max_pieces": cap,
                  "max_pieces_reason": (
                      (qc.get("max_pieces_reason", "") +
                       f" · capped to {cap} by puzzle metrics").strip(" ·"))}

        img = load_image(res.image_bytes)
        w = warmth(img)
        full_bytes, ext = encode_full(img)
        full_rel = f"images/{eid}.{ext}"
        thumb_rel = f"previews/{eid}.webp"
        _write(os.path.join(site, full_rel), full_bytes)
        _write(os.path.join(site, thumb_rel), encode_preview(img))
        entry = catalog_writer.entry(spec, qc, entry_id=eid, full_rel=full_rel,
                                     thumb_rel=thumb_rel, warmth=w, quality=quality)
        entry["_qc"] = qc
        entry["_puzzle"] = pz
        entry["_cost"] = round(res.cost_usd, 4)
        entry["_req_style"] = spec.style["key"]
        entry["_profile"] = getattr(spec, "composition_profile", "")
        entry["_viewpoint"] = spec.viewpoint
        entry["_lighting"] = getattr(spec, "lighting", "")
        entry["_weather"] = getattr(spec, "weather", "")
        accepted.append(entry)

    # Pilot (and --no-warm-cap) keep every accepted picture; otherwise warm-over-
    # cap pictures are moved to the reserve.
    if pilot or args.no_warm_cap:
        reserved = []
    else:
        accepted, reserved = _enforce_diversity(accepted)
    # Move reserved (warm-over-cap) pictures out of the published tree; they are
    # held for manual selection and NOT added to the catalogue.
    for e in reserved:
        _reserve_files(site, e)
    # Deterministic pricing: ~20% of the batch is paid (150/120 by wow), rest free.
    pricing.apply_prices(accepted)
    summary = gallery.diversity_summary(accepted)
    qc_cost = qc_in * config.QC_IN_PRICE + qc_out * config.QC_OUT_PRICE
    report = {
        "generated_at": dt.datetime.now().isoformat(timespec="seconds"),
        "provider": provider.key, "model": config.IMAGE_MODEL,
        "quality": args.compare or args.quality, "size": args.size,
        "qc_model": config.QC_MODEL,
        "cost_usd": round(budget.spent_usd + qc_cost, 4),
        "image_cost_usd": round(budget.spent_usd, 4),
        "qc_cost_usd": round(qc_cost, 4), "qc_tokens": {"in": qc_in, "out": qc_out},
        "cost_cap": budget.max_cost_usd,
        "images": budget.images, "image_cap": budget.max_images,
        "stopped": stopped, "accepted": len(accepted), "rejected": len(rejected),
        "reserved": len(reserved),
        "diversity": summary,
        "creative_director": {
            "model": config.CD_MODEL, "brainstormed": len(cd_ideas),
            "chosen": sum(1 for i in cd_ideas if i.chosen),
            "ideas": [{"subject": i.subject, "theme": i.theme, "wow": i.wow,
                       "puzzle": i.puzzle, "score": round(i.score, 1),
                       "chosen": i.chosen, "note": i.note,
                       "composition_profile": getattr(i, "composition_profile", ""),
                       "viewpoint": i.viewpoint,
                       "palette_family": getattr(i, "palette_family", ""),
                       "world": getattr(i, "world", ""),
                       "motifs": getattr(i, "motifs", [])} for i in cd_ideas],
        },
        "per_image": [{"id": e["id"], "quality": e.get("quality"),
                       "score": e["_qc"]["score"],
                       "assemble_interest": e["_qc"].get("assemble_interest"),
                       "reasons": e["_qc"]["reasons"],
                       "cost_usd": e.get("_cost"), "warmth": e["warmth"],
                       "requested_style": e.get("_req_style"),
                       "composition_profile": e.get("_profile"),
                       "viewpoint": e.get("_viewpoint"),
                       "lighting": e.get("_lighting"), "weather": e.get("_weather"),
                       "style": e["style"], "palette": e["palette"],
                       "season": e["_qc"].get("season"),
                       "max_pieces": e["_qc"].get("max_pieces"),
                       "max_pieces_reason": e["_qc"].get("max_pieces_reason"),
                       "dark_warning": (e["_puzzle"].get("warnings") or [None])[0],
                       "puzzle": {k: e["_puzzle"].get(k) for k in
                                  ("sharpness", "flat_fraction", "color_zones",
                                   "twin_fraction", "twin_fraction_fine",
                                   "dominant_tone", "dark_fraction", "pieces_cap")}}
                      for e in accepted],
        "rejected_items": rejected,
        "reserved_items": [{"id": e["id"], "style": e.get("style"),
                            "palette": e.get("palette"), "warmth": e.get("warmth"),
                            "category": e.get("category"),
                            "score": e.get("_qc", {}).get("score"),
                            "max_pieces": e.get("_qc", {}).get("max_pieces"),
                            "thumb": e.get("_reserve_thumb"),
                            "puzzle": {k: (e.get("_puzzle") or {}).get(k) for k in
                                       ("sharpness", "flat_fraction", "color_zones",
                                        "twin_fraction", "twin_fraction_fine",
                                        "dominant_tone")}}
                           for e in reserved],
    }

    # Merge catalog (strip transient keys), write gallery + report + index.
    pub = [{k: v for k, v in e.items() if not k.startswith("_")} for e in accepted]
    os.makedirs(site, exist_ok=True)
    catalog_path = os.path.join(site, "catalog.json")
    doc = catalog_writer.merge_into(catalog_path, pub)
    with open(catalog_path, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)

    with open(os.path.join(config.REPO_ROOT, "GALLERY.md"), "w", encoding="utf-8") as f:
        f.write(gallery.render_gallery(accepted, rejected, summary, report,
                                       reserved=reserved))
    runs = os.path.join(config.RUNS_DIR,
                        dt.datetime.now().strftime("%Y%m%d-%H%M%S"))
    os.makedirs(runs, exist_ok=True)
    with open(os.path.join(runs, "report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    _write_index(site, doc)

    print(json.dumps({"accepted": report["accepted"],
                      "rejected": report["rejected"],
                      "cost_usd": report["cost_usd"], "stopped": stopped},
                     ensure_ascii=False))
    return report


def _write_index(site: str, doc: dict):
    # A self-updating page: it fetches catalog.json at load, so it ALWAYS matches
    # the published catalogue exactly (never shows removed/rejected items). The
    # shell is static and lives in the repo at site/index.html; we only (re)write
    # it if it's missing, so edits to that file are preserved.
    path = os.path.join(site, "index.html")
    if os.path.exists(path):
        return
    html = (
        '<!doctype html><html lang="ru"><meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width,initial-scale=1">\n'
        '<title>SnapPuzzle content</title>\n'
        '<style>body{font-family:system-ui;margin:16px;background:#14121f;'
        'color:#eee}a{color:#9cf}.grid{display:grid;grid-template-columns:'
        'repeat(auto-fill,minmax(150px,1fr));gap:10px;margin-top:14px}figure'
        '{margin:0}img{width:100%;border-radius:10px;display:block}figcaption'
        '{font-size:12px;opacity:.85}</style>\n'
        '<h1>SnapPuzzle content</h1><p id="meta">загрузка…</p>'
        '<div class="grid" id="grid"></div>\n<script>\n'
        "fetch('catalog.json',{cache:'no-store'}).then(r=>r.json()).then(d=>{\n"
        " document.getElementById('meta').innerHTML=d.count+' картинок · '+"
        "'<a href=\"catalog.json\">catalog.json</a>';\n"
        " document.getElementById('grid').innerHTML=(d.items||[]).map(it=>"
        "'<figure><img loading=\"lazy\" src=\"'+it.files.thumb+'\"><figcaption>'+"
        "((it.title&&it.title.ru)||it.id)+' · '+(it.style||'')+'/'+(it.palette||'')"
        "+'</figcaption></figure>').join('');});\n</script></html>")
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)


def main():
    p = argparse.ArgumentParser(description="SnapPuzzle content pipeline")
    p.add_argument("--count", type=int, default=6)
    p.add_argument("--themes", nargs="*", default=None,
                   help="force theme keys (e.g. winter new_year); default = by date")
    p.add_argument("--provider", default=config.IMAGE_PROVIDER)
    p.add_argument("--quality", default=config.IMAGE_QUALITY)
    p.add_argument("--size", default=config.IMAGE_SIZE,
                   help="1024x1536 (std) | 1536x2304 (150+ pieces) | "
                        "2048x3072 (experimental, long edge >2560)")
    p.add_argument("--compare", default=None,
                   help="comma qualities to pair per subject, e.g. 'medium,high'")
    p.add_argument("--no-ideas", action="store_true",
                   help="skip the creative-director idea step")
    p.add_argument("--subjects-file", default=None,
                   help="YAML list of curated subjects to generate (bypasses the "
                        "creative-director brainstorm; used for targeted pilots)")
    p.add_argument("--styles", nargs="*", default=None,
                   help="style pilot: one picture per listed style key "
                        "(e.g. cinematic_photo anime_scenic ...); implies "
                        "--no-warm-cap and skips the creative director")
    p.add_argument("--no-warm-cap", action="store_true",
                   help="keep every accepted picture (do not reserve warm-over-cap)")
    p.add_argument("--date", default=None, help="ISO date to simulate (scheduling)")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--max-cost", type=float, default=config.MAX_COST_USD)
    p.add_argument("--max-images", type=int, default=config.MAX_IMAGES)
    p.add_argument("--out", default=config.SITE_DIR)
    p.add_argument("--dry-run", action="store_true",
                   help="offline stubs — no API, no key, no cost")
    run(p.parse_args())


if __name__ == "__main__":
    main()
