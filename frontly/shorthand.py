"""Shorthands that expand into the verbose JSON the Frontly V1 editor stores, plus a page diff.

Shorthand keys accepted on any block (removed after expansion):

- ``columns`` (Table, DataGrid, Grid...) -> ``columnData``: only the listed columns are shown, in that order;
  every other column of the data source, including relation columns ``<field>__<other column>``, is set to
  ``active: false`` (``columnData.order`` alone does not hide anything).
- ``fields`` (Form, InfoList...) -> ``fieldData`` (same rules).
  Items are a column key or ``{"key": ..., "label": ..., <any per-field config>}``.
  Not on blocks where the key is a real editor property: ``Grid``/``Kanban``/``Calendar`` ``fields`` are the card
  fields (``[{"key", "fontStyle", "label"}]``) and ``Kanban`` ``columns`` are the board columns
  (``[{"label", "value"}]``); those are stored as they are.
- ``filters`` -> ``hiddenFilters``: ``{"construction_id": "1"}`` or a list of ``{"key", "value", ...}``.
- ``show_if`` -> ``displayConditions`` (blocks, pages) or ``conditions`` (``fields`` / ``columns`` items, Menu
  items); ``run_if`` -> ``conditions`` on action steps; ``permissions`` -> ``showCreate`` / ``showEdit`` /
  ``showDelete`` + ``createConditions`` / ... (see ``frontly.conditions``).
"""
from __future__ import annotations

import copy
from typing import Any

from .conditions import conditions, expand_permissions

FIELD_KEY = {"columns": "columnData", "fields": "fieldData"}


def relation_keys(config: dict, ds_id: Any) -> list[str]:
    """Relation columns the editor adds to data source ``ds_id`` (from ``app.data_relations``)."""
    sheets = {s.get("id"): s for s in config.get("spreadsheets", [])}
    out: list[str] = []
    for rel in (config.get("app") or {}).get("data_relations") or []:
        if rel.get("sheet2") != ds_id:
            continue
        prefix = rel.get("relationId") or rel.get("column2")
        for h in _sheet_keys(sheets.get(rel.get("sheet1")) or {}):
            out.append(f"{prefix}__{h}")
    return list(dict.fromkeys(out))


def _sheet_keys(src: dict) -> list[str]:
    """Headers + field_data keys + keys seen in the cached rows (sheets often have stale/extra columns)."""
    keys = list(src.get("headers") or [])
    keys += list(((src.get("field_data") or {}).get("config") or {}).keys())
    for row in (src.get("data") or [])[:50]:
        if isinstance(row, dict):
            keys += [k for k in row if k != "frontly_data"]
    return list(dict.fromkeys(keys))


def all_column_keys(config: dict, ds_id: Any) -> list[str]:
    src = next((s for s in config.get("spreadsheets", []) if s.get("id") == ds_id), None)
    if src is None:
        return []
    keys = [h for h in _sheet_keys(src) if h != "frontly_id"]
    keys += relation_keys(config, ds_id)
    return list(dict.fromkeys(keys))


def _expand_fields(items: list, ds_keys: list[str], existing: dict | None) -> dict:
    order: list[str] = []
    conf: dict[str, dict] = {}
    for it in items:
        if isinstance(it, str):
            key, extra = it, {}
        elif isinstance(it, dict) and it.get("key"):
            key, extra = it["key"], {k: v for k, v in it.items() if k != "key"}
        else:
            raise ValueError(f"invalid column/field item: {it!r}")
        order.append(key)
        if "show_if" in extra:
            extra["conditions"] = conditions(extra.pop("show_if"))
        old = ((existing or {}).get("config") or {}).get(key, {})
        conf[key] = {**old, **extra, "active": True}
    for key in ds_keys:
        if key not in conf:
            conf[key] = {**(((existing or {}).get("config") or {}).get(key, {})), "active": False}
    return {"order": order, "config": conf}


def _expand_filters(filters: Any) -> list[dict]:
    if isinstance(filters, dict):
        filters = [{"key": k, "value": v} if not isinstance(v, dict) else {"key": k, **v}
                   for k, v in filters.items()]
    out = []
    for i, f in enumerate(filters or [], start=1):
        f = dict(f)
        f.setdefault("id", i)
        f.setdefault("label", f.get("key"))
        if f.get("value") is not None and not isinstance(f["value"], str):
            f["value"] = str(f["value"])
        out.append(f)
    return out


def _native_props(component: Any) -> set:
    from .validate import catalog  # lazy: validate imports nothing from here, but keep the module light
    props = catalog().get("blocks", {}).get(component, {}).get("properties", [])
    return {p.get("id") or p.get("key") for p in props}


def expand_block(block: dict, config: dict | None) -> dict:
    b = copy.deepcopy(block)
    native = _native_props(b.get("componentId"))
    for short, full in FIELD_KEY.items():
        if short in b and short not in native:
            items = b.pop(short)
            ds_keys = all_column_keys(config, b.get("spreadsheet")) if config else []
            b[full] = _expand_fields(items, ds_keys, b.get(full))
    if "filters" in b:
        b["hiddenFilters"] = _expand_filters(b.pop("filters"))
    if "show_if" in b:
        b["displayConditions"] = conditions(b.pop("show_if"))
    if "permissions" in b:
        expand_permissions(b, b.pop("permissions"))
    if b.get("componentId") == "Menu":
        for it in b.get("items") or []:
            if isinstance(it, dict) and "show_if" in it:
                it["conditions"] = conditions(it.pop("show_if"))
    return b


def expand_page(page: dict, config: dict | None) -> dict:
    p = copy.deepcopy(page)
    p["blocks"] = [expand_block(b, config) for b in p.get("blocks", []) or []]
    if "show_if" in p:
        p["displayConditions"] = conditions(p.pop("show_if"))
    for a in p.get("actions") or []:
        for st in (a.get("steps") or []) if isinstance(a, dict) else []:
            if isinstance(st, dict) and "run_if" in st:
                st["conditions"] = conditions(st.pop("run_if"))
    return p


def page_diff(old: dict, new: dict) -> dict:
    """Block-level diff between two versions of a page."""
    ob = {b.get("id"): b for b in old.get("blocks", []) or []}
    nb = {b.get("id"): b for b in new.get("blocks", []) or []}
    changed = {}
    for bid in ob.keys() & nb.keys():
        keys = sorted(k for k in set(ob[bid]) | set(nb[bid]) if ob[bid].get(k) != nb[bid].get(k))
        if keys:
            changed[bid] = keys
    oa = {a.get("id"): a for a in old.get("actions", []) or []}
    na = {a.get("id"): a for a in new.get("actions", []) or []}
    page_keys = sorted(k for k in (set(old) | set(new)) - {"blocks", "actions"} if old.get(k) != new.get(k))
    return {
        "blocks_added": sorted((nb.keys() - ob.keys()), key=str),
        "blocks_removed": sorted((ob.keys() - nb.keys()), key=str),
        "blocks_changed": changed,
        "actions_added": sorted((na.keys() - oa.keys()), key=str),
        "actions_removed": sorted((oa.keys() - na.keys()), key=str),
        "actions_changed": sorted((k for k in oa.keys() & na.keys() if oa[k] != na[k]), key=str),
        "page_props_changed": page_keys,
    }
