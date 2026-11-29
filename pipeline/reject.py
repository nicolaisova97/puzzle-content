"""Removes pictures from the staged batch (used by the `reject:` PR comment).

    python -m pipeline.reject --site site id1 id2 ...

Drops the ids from site/catalog.json, deletes their image + preview files, and
strikes their rows out of GALLERY.md. Merging the PR then publishes only the rest.
"""
from __future__ import annotations

import argparse
import glob
import json
import os

from . import config


def reject(site: str, ids: list[str]) -> list[str]:
    ids = [i.strip() for i in ids if i.strip()]
    removed = []
    catalog_path = os.path.join(site, "catalog.json")
    if os.path.exists(catalog_path):
        doc = json.load(open(catalog_path, encoding="utf-8"))
        kept = [it for it in doc.get("items", []) if it["id"] not in ids]
        removed = [it["id"] for it in doc.get("items", []) if it["id"] in ids]
        doc["items"], doc["count"] = kept, len(kept)
        json.dump(doc, open(catalog_path, "w", encoding="utf-8"),
                  ensure_ascii=False, indent=2)
    # Delete media.
    for i in ids:
        for pat in (f"images/{i}.*", f"previews/{i}.*"):
            for p in glob.glob(os.path.join(site, pat)):
                os.remove(p)
    # Strike rows out of GALLERY.md.
    gpath = os.path.join(config.REPO_ROOT, "GALLERY.md")
    if os.path.exists(gpath):
        lines = open(gpath, encoding="utf-8").read().splitlines()
        out = []
        for ln in lines:
            if any(f"`{i}`" in ln for i in ids) and ln.startswith("|"):
                out.append(f"| ❌ rejected — {ln.strip('|')}")
            else:
                out.append(ln)
        open(gpath, "w", encoding="utf-8").write("\n".join(out) + "\n")
    return removed


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--site", default=config.SITE_DIR)
    p.add_argument("ids", nargs="+")
    args = p.parse_args()
    removed = reject(args.site, args.ids)
    print(f"removed {len(removed)}: {', '.join(removed) if removed else '(none matched)'}")


if __name__ == "__main__":
    main()
