"""Renders the review gallery (GALLERY.md) and PR body, plus the batch diversity
summary. Previews are relative paths so GitHub (incl. the mobile app) renders
them when viewing the branch.
"""
from __future__ import annotations

from collections import Counter

from . import config


def diversity_summary(items: list[dict]) -> dict:
    n = len(items) or 1
    warm = sum(1 for it in items if it.get("warmth", 0) > config.WARMTH_WARM_CUTOFF)
    return {
        "count": len(items),
        "warm": warm,
        "warm_fraction": round(warm / n, 3),
        "warm_cap": round(config.MAX_WARM_FRACTION, 3),
        "warm_ok": warm <= config.MAX_WARM_FRACTION * len(items) + 1e-9,
        "by_style": dict(Counter(it.get("style") for it in items)),
        "by_palette": dict(Counter(it.get("palette") for it in items)),
        "by_time": dict(Counter(it.get("time_of_day") for it in items)),
        "mean_warmth": round(sum(it.get("warmth", 0) for it in items) / n, 3),
    }


def render_gallery(accepted: list[dict], rejected: list[dict], summary: dict,
                   report: dict, reserved: list[dict] | None = None) -> str:
    reserved = reserved or []
    L = ["# Batch review\n",
         f"- Images: **{len(accepted)}** accepted"
         f"{', **' + str(len(reserved)) + '** held in reserve (warm)' if reserved else ''}"
         f"{', ' + str(len(rejected)) + ' auto-rejected' if rejected else ''}.",
         f"- Run cost: **${report.get('cost_usd', 0):.3f}** "
         f"(cap ${report.get('cost_cap', config.MAX_COST_USD):.2f}), "
         f"provider `{report.get('provider')}`, model `{report.get('model')}`.",
         f"- Warm palettes: **{summary['warm']}/{summary['count']}** "
         f"(cap {summary['warm_cap']:.0%}) — "
         f"{'✅ balanced' if summary['warm_ok'] else '⚠️ too warm'}.",
         f"- Styles: {summary['by_style']}",
         f"- Palettes: {summary['by_palette']} · Times: {summary['by_time']}\n",
         "## Reject from your phone\n",
         "Comment on this PR with, e.g. `reject: id1, id2` to drop those pictures. "
         "**Merge = approve the rest.**\n",
         "| preview | id (copy to reject) | title | style (asked→seen) · profile · time | quality | AI | assemble | max◆ | puzzle (sharp·flat·zones·twin·twin12×16·tone·dark) | warmth |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for it in accepted:
        # GALLERY.md lives at the repo root; previews live under site/, so the
        # rendered path must be site/previews/... for GitHub (web + mobile).
        thumb = f"site/{it['files']['thumb']}"
        qc = it.get("_qc", {})
        pz = it.get("_puzzle", {}) or {}
        req = it.get("_req_style")
        style_cell = (f"{req}→{it.get('style')}" if req and req != it.get("style")
                      else (req or it.get("style")))
        profile = it.get("_profile") or it.get("composition_profile") or "—"
        warn = pz.get("warnings") or []
        dark = f"{pz.get('dark_fraction','?')}{'⚠️' if warn else ''}"
        L.append(
            f"| <img src=\"{thumb}\" width=\"150\"> | `{it['id']}` | "
            f"{it['title']['ru']} / {it['title']['en']} | "
            f"{style_cell} · {profile} · {it.get('time_of_day')} | "
            f"**{it.get('quality')}** | {qc.get('score','?')}/10 | "
            f"{qc.get('assemble_interest','?')}/10 | "
            f"{qc.get('max_pieces','?')} | "
            f"{pz.get('sharpness','?')}·{pz.get('flat_fraction','?')}·"
            f"{pz.get('color_zones','?')}·{pz.get('twin_fraction','?')}·"
            f"{pz.get('twin_fraction_fine','?')}·"
            f"{pz.get('dominant_tone','?')}·{dark} | "
            f"{it.get('warmth')} |")
    if reserved:
        L.append("\n## Резерв (тёплая палитра — НЕ публикуется; выбери вручную)\n")
        L.append("Эти кадры прошли судью, но тёплые сверх лимита. Они в "
                 "`pool/reserve/` и в каталог не попадают — назови id, чтобы "
                 "опубликовать. (Категория «Еда» от лимита освобождена.)\n")
        L.append("| preview | id | категория | style · palette | "
                 "puzzle (sharp·flat·zones·twin·tone) | warmth |")
        L.append("|---|---|---|---|---|---|")
        for it in reserved:
            thumb = it.get("_reserve_thumb") or f"pool/reserve/{it['files']['thumb']}"
            pz = it.get("_puzzle", {}) or {}
            L.append(
                f"| <img src=\"{thumb}\" width=\"150\"> | `{it['id']}` | "
                f"{it.get('category')} | {it.get('style')} · {it.get('palette')} | "
                f"{pz.get('sharpness','?')}·{pz.get('flat_fraction','?')}·"
                f"{pz.get('color_zones','?')}·{pz.get('twin_fraction','?')}·"
                f"{pz.get('dominant_tone','?')} | {it.get('warmth')} |")

    if rejected:
        L.append("\n## Auto-rejected (puzzle pre-check or vision judge)\n")
        L.append("Saved in `pool/rejected/` (not published) so you can review them.\n")
        for r in rejected:
            thumb = r.get("thumb")
            img = f"<img src=\"{thumb}\" width=\"110\"> " if thumb else ""
            L.append(f"- {img}`{r['id']}` — score {r['qc'].get('score','?')}/10: "
                     f"{'; '.join(r['qc'].get('reasons', []))}")

    cd = report.get("creative_director") or {}
    if cd.get("ideas"):
        L.append(f"\n## Creative director — {cd['chosen']}/{cd['brainstormed']} "
                 f"ideas chosen (`{cd.get('model')}`)\n")
        L.append("| ✓ | idea | theme | world | palette family | profile | wow | puzzle |")
        L.append("|---|---|---|---|---|---|---|---|")
        for it in sorted(cd["ideas"], key=lambda x: x["score"], reverse=True):
            L.append(f"| {'✅' if it['chosen'] else ''} | {it['subject']} | "
                     f"{it['theme']} | {it.get('world','')} | "
                     f"{it.get('palette_family','')} | "
                     f"{it.get('composition_profile','')} | "
                     f"{it['wow']} | {it['puzzle']} |")
    return "\n".join(L) + "\n"


def pr_body(summary: dict, report: dict) -> str:
    return (
        f"Automated content batch — {summary['count']} picture(s).\n\n"
        f"- Cost: ${report.get('cost_usd', 0):.3f} / ${report.get('cost_cap'):.2f} cap\n"
        f"- Warm palettes {summary['warm']}/{summary['count']} "
        f"({'balanced' if summary['warm_ok'] else 'TOO WARM'})\n"
        f"- Styles {summary['by_style']}\n\n"
        "👉 **Review the gallery in [`GALLERY.md`](./GALLERY.md).**\n\n"
        "Reject individual pictures from your phone by commenting "
        "`reject: id1, id2`. **Merge to approve & publish.**\n"
    )
