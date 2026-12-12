"""Themes for Frontly V1 pages (experimental).

A theme (themes/<name>.json) has up to four layers, all verified live on 2026-12-12:

- ``page_root``   -> ``page.customCss.root`` (CSS declarations for the page container).
- ``page_css``    -> a hidden-ish RichText block whose content is a one-line ``<style>`` tag. The RichText
                     renderer parses HTML and keeps ``<style>``, so this CSS applies to the whole document
                     while the page is open (fonts, headings, tables). Must be ONE line: the renderer wraps
                     every line in ``<p>``.
- ``block_css``   -> merged into each block's ``customCss`` object. Keys per component (from the editor):
                     ``blockContainer`` + ``blockLabel`` (Table, Grid, Kanban, Calendar, InfoList, Form, Stat,
                     Chart, QuoteCalculator, Timeline), ``container`` (Row, Column), ``buttonContainer``
                     (Button), ``text`` (Text), ``tableHeaderText`` (Table). Values are styled-components CSS,
                     so nested rules like ``&:hover { ... }`` work. ``_data`` applies to every data block.
- ``app_styling`` / ``primary_color`` -> app settings (app-wide; only when apply_app_styling=True).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

THEMES_DIR = Path(__file__).resolve().parent.parent / "themes"
THEME_BLOCK_LABEL = "__theme__"
DATA_BLOCKS = {"Table", "Grid", "Kanban", "Calendar", "InfoList", "Form", "Stat", "Chart",
               "QuoteCalculator", "Timeline"}
ALLOWED_KEYS = {
    **{c: {"blockContainer", "blockLabel"} for c in DATA_BLOCKS},
    "Table": {"blockContainer", "blockLabel", "tableHeaderText"},
    "Row": {"container", "blockContainer"},
    "Column": {"container", "blockContainer"},
    "Button": {"buttonContainer"},
    "Text": {"text"},
}


def list_themes() -> list[dict]:
    out = []
    for f in sorted(THEMES_DIR.glob("*.json")):
        t = json.loads(f.read_text(encoding="utf-8"))
        out.append({"name": t.get("name", f.stem), "description": t.get("description", "")})
    return out


def load_theme(theme: str | dict) -> dict:
    if isinstance(theme, dict):
        return theme
    f = THEMES_DIR / f"{theme}.json"
    if not f.is_file():
        raise ValueError(f"Unknown theme '{theme}'. Available: {[t['name'] for t in list_themes()]}")
    return json.loads(f.read_text(encoding="utf-8"))


def style_tag(theme: dict) -> str:
    css = theme.get("page_css") or []
    if isinstance(css, list):
        css = " ".join(css)
    css = " ".join(css.split())  # one line (the RichText renderer wraps each line in <p>)
    return f"<style>{css}</style>" if css else ""


def theme_page(page: dict, theme: str | dict, overwrite: bool = False) -> tuple[dict, dict[str, Any]]:
    """Return (new_page, summary). Pure function: does not call the API."""
    t = load_theme(theme)
    page = json.loads(json.dumps(page))  # deep copy
    blocks = page.setdefault("blocks", [])
    summary: dict[str, Any] = {"theme": t.get("name"), "styled_blocks": [], "theme_block": None}

    if t.get("page_root"):
        page.setdefault("customCss", {})
        if not isinstance(page["customCss"], dict):
            page["customCss"] = {}
        page["customCss"]["root"] = t["page_root"]

    tag = style_tag(t)
    existing = next((b for b in blocks if b.get("componentId") == "RichText"
                     and b.get("label") == THEME_BLOCK_LABEL), None)
    if tag:
        if existing:
            existing["content"] = tag
            summary["theme_block"] = existing["id"]
        else:
            new_id = max([b.get("id", 0) for b in blocks if isinstance(b.get("id"), int)] + [0]) + 1
            blk = {"id": new_id, "componentId": "RichText", "label": THEME_BLOCK_LABEL, "content": tag,
                   "layoutParent": None}
            if page.get("newLayoutSystem"):
                blk.update({"columnSpan": 4, "rowSpan": 1})
            blocks.append(blk)  # last, so its empty box sits at the bottom of the page
            summary["theme_block"] = new_id

    bcss = t.get("block_css") or {}
    for b in blocks:
        comp = b.get("componentId")
        layers = []
        if comp in DATA_BLOCKS and "_data" in bcss:
            layers.append(bcss["_data"])
        if comp in bcss:
            layers.append(bcss[comp])
        if not layers:
            continue
        cur = b.get("customCss") if isinstance(b.get("customCss"), dict) else {}
        allowed = ALLOWED_KEYS.get(comp, set())
        changed = False
        for layer in layers:
            for k, v in layer.items():
                if k not in allowed:
                    continue
                if overwrite or not cur.get(k) or cur.get(k) in _theme_values(bcss, k):
                    cur[k] = v
                    changed = True
        if changed:
            b["customCss"] = cur
            summary["styled_blocks"].append(b.get("id"))
    return page, summary


def _theme_values(bcss: dict, key: str) -> set[str]:
    """Values a theme could have written before (so re-applying another theme replaces them)."""
    vals = set()
    for f in THEMES_DIR.glob("*.json"):
        try:
            for layer in (json.loads(f.read_text(encoding="utf-8")).get("block_css") or {}).values():
                if key in layer:
                    vals.add(layer[key])
        except Exception:
            continue
    for layer in bcss.values():
        if key in layer:
            vals.add(layer[key])
    return vals
