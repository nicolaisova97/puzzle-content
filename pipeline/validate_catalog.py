"""Validates a catalog.json against the SnapPuzzle app format
(schema `snappuzzle.catalog/1`). Exits non-zero on any problem, so a PR with a
malformed catalogue fails CI and cannot be merged.

    python -m pipeline.validate_catalog site/catalog.json
"""
from __future__ import annotations

import json
import re
import sys

import yaml

from . import config

VALID_DIFFICULTY = {"easy", "medium", "hard"}
SCHEMA = "snappuzzle.catalog/1"
ID_RE = re.compile(r"^[a-z0-9_]{1,32}$")


def valid_categories() -> set[str]:
    """The category KEYS the app recognises — the calendar's categories map."""
    with open(f"{config.THEME_DIR}/calendar.yaml", encoding="utf-8") as f:
        cal = yaml.safe_load(f)
    return set(cal.get("categories", {}).keys())


def validate(doc: dict) -> list[str]:
    errs: list[str] = []
    cats = valid_categories()
    if doc.get("schema") != SCHEMA:
        errs.append(f"schema must be {SCHEMA!r}, got {doc.get('schema')!r}")
    items = doc.get("items")
    if not isinstance(items, list):
        return errs + ["'items' must be a list"]
    if doc.get("count") != len(items):
        errs.append(f"count {doc.get('count')} != len(items) {len(items)}")
    seen = set()
    for it in items:
        i = it.get("id", "?")
        p = f"item {i!r}"
        if not (isinstance(i, str) and ID_RE.match(i)):
            errs.append(f"{p}: id must match [a-z0-9_]{{1,32}}")
        if i in seen:
            errs.append(f"{p}: duplicate id")
        seen.add(i)
        if it.get("category") not in cats:
            errs.append(f"{p}: category {it.get('category')!r} not a known key "
                        f"({sorted(cats)})")
        if it.get("difficulty") not in VALID_DIFFICULTY:
            errs.append(f"{p}: difficulty {it.get('difficulty')!r} invalid")
        t = it.get("title") or {}
        for lang in ("ru", "en"):
            v = t.get(lang)
            if not isinstance(v, str) or not v:
                errs.append(f"{p}: title.{lang} missing")
            elif len(v) > 22:
                errs.append(f"{p}: title.{lang} > 22 chars ({len(v)})")
        if not isinstance(it.get("tags"), list) or not it["tags"]:
            errs.append(f"{p}: tags must be a non-empty list")
        f = it.get("files") or {}
        for k in ("full", "thumb"):
            if not isinstance(f.get(k), str) or not f[k]:
                errs.append(f"{p}: files.{k} missing")
        if not isinstance(it.get("price"), int):
            errs.append(f"{p}: price must be an int")
        for k in ("source", "license"):
            if not isinstance(it.get(k), str) or not it[k]:
                errs.append(f"{p}: {k} missing")
        fl = it.get("flags") or {}
        for k in ("isNew", "isRare", "isPro"):
            if not isinstance(fl.get(k), bool):
                errs.append(f"{p}: flags.{k} must be bool")
    return errs


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else f"{config.SITE_DIR}/catalog.json"
    with open(path, encoding="utf-8") as f:
        doc = json.load(f)
    errs = validate(doc)
    if errs:
        print(f"❌ catalog format invalid ({len(errs)} problem(s)) in {path}:")
        for e in errs:
            print("  -", e)
        sys.exit(1)
    print(f"✅ {path}: {doc.get('count')} items — valid app format")


if __name__ == "__main__":
    main()
