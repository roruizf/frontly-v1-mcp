"""Validation of Frontly V1 pages against the editor catalog and the app config.

Returns (errors, warnings). Errors block saving; warnings are reported but do not block
(the catalog is reverse-engineered and may not know every valid property).
"""
from __future__ import annotations

import re

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from .conditions import check_block as check_block_conditions
from .conditions import check_conditions, open_permissions

CATALOG = Path(__file__).resolve().parent.parent / "docs" / "blocks" / "catalog.json"

# Properties the editor sets on almost any block even if they are not in its panel.
COMMON_PROPS = {
    "id", "componentId", "label", "parent", "layoutParent", "columnSpan", "rowSpan", "gridPosition",
    "backgroundColor", "displayConditions", "hiddenFilters", "visibleFilters", "customCss", "spreadsheet",
    "fieldData", "columnData", "clickAction", "recordClickAction", "borderStyle", "borderColor",
    "borderRadius", "padding", "minHeight", "width", "height", "hideHeader", "labelColor", "fontColor",
    "visibleFiltersTheme", "showRecordCount", "isCustomBlock", "customBlock", "reusableBlockId",
    "fillRemainingSpace", "margin", "parentComponentId", "removeFromLayout", "content", "userGroups", "inputs", "customRecordClickAction",
    "resultsPerPage", "showSearch", "showCreate", "sortingColumn", "sortingDirection",
    "showEdit", "showDelete",
}
# Components found in real pages even though they are not in the panel registry.
EXTRA_COMPONENTS = {"DataGrid", "MultiForm", "CustomBlock", "Menu", "Layout"}
ACTION_REF_PROPS = ("clickAction", "recordClickAction", "submitAction", "rowClickAction", "buttonAction",
                    "customRecordClickAction")


@lru_cache(maxsize=1)
def catalog() -> dict:
    if not CATALOG.is_file():
        return {"blocks": {}, "actions": {}}
    return json.loads(CATALOG.read_text(encoding="utf-8"))


def _known_props(component: str) -> set[str]:
    props = catalog().get("blocks", {}).get(component, {}).get("properties", [])
    return {p.get("id") or p.get("key") for p in props} | COMMON_PROPS


INCREMENT_PIPE_RE = re.compile(r"\|\s*(increment|decrement)\b")
CELL_RE = re.compile(r"^[A-Z]{1,3}[1-9][0-9]*$")
FIELD_TYPES = {"Input", "Select", "Switch", "Checkbox", "DateTimePicker", "TextArea", "Hidden", "MultiSelect",
               "ImageUpload", "FileUpload", "Signature"}


def _check_field(tag: str, f: dict, errs: list[str], warns: list[str], quote: bool = False) -> None:
    """Field rules as Frontly's validateFields applies them (editor bundle): customRegex runs first, even on an
    empty optional field; required is on unless required=false (switches excepted); isNumber accepts digits and
    one dot only; min/maxOffset count characters on text and compare values on numbers; isAlphabetical allows
    only a-z, A-Z and spaces (no accents, no ñ)."""
    comp = f.get("componentId", "Input")
    if quote and not CELL_RE.match(str(f.get("cell", ""))):
        errs.append(f"{tag}: cell {f.get('cell')!r} is not a cell like C16")
    if comp not in FIELD_TYPES:
        warns.append(f"{tag}: unusual field type {comp!r}")
    if comp in ("Select", "MultiSelect") and not f.get("options") and not f.get("optionsFromSheet"):
        errs.append(f"{tag}: a Select needs options")
    for k in ("minOffset", "maxOffset"):
        v = f.get(k)
        if v not in (None, "") and not str(v).lstrip("-").isdigit():
            errs.append(f"{tag}: {k}={v!r} must be a whole number")
    if f.get("minOffset") not in (None, "") and f.get("maxOffset") not in (None, "") and \
            str(f["minOffset"]).lstrip("-").isdigit() and str(f["maxOffset"]).lstrip("-").isdigit() and \
            int(f["minOffset"]) > int(f["maxOffset"]):
        errs.append(f"{tag}: minOffset is greater than maxOffset")
    rx = f.get("customRegex")
    if rx:
        try:
            pat = re.compile(str(rx).strip("/"))
        except re.error as e:
            errs.append(f"{tag}: customRegex does not compile ({e})")
        else:
            if f.get("required") is False and not pat.search(""):
                warns.append(f"{tag}: optional field, but customRegex rejects an empty value (Frontly checks the "
                             "regex first): allow empty, e.g. ^$|<pattern>")
            if not f.get("customRegexError"):
                warns.append(f"{tag}: customRegex without customRegexError shows 'Custom regex failed'")
    if f.get("isAlphabetical"):
        warns.append(f"{tag}: isAlphabetical rejects accents and ñ (only a-z, A-Z, spaces); use a customRegex "
                     "for names in Spanish")
    if f.get("isNumber") and f.get("isPrice"):
        warns.append(f"{tag}: isNumber and isPrice together: the stricter one wins")
    if comp in ("Switch", "Checkbox") and f.get("required") and not f.get("isTrue"):
        warns.append(f"{tag}: required is ignored on switches; use isTrue to force it on")
    if comp == "DateTimePicker" and f.get("defaultValue") and not re.match(r"^\d{4}[-/]\d{2}[-/]\d{2}",
                                                                          str(f["defaultValue"])):
        warns.append(f"{tag}: date default {f['defaultValue']!r} is not in a YYYY-MM-DD style format")


def validate_page(page: dict, config: dict | None = None) -> tuple[list[str], list[str]]:
    errs: list[str] = []
    warns: list[str] = []
    if not isinstance(page.get("id"), int):
        errs.append("page.id must be an existing integer (use create_page first)")
    for k in ("name", "route"):
        if not page.get(k):
            errs.append(f"missing page.{k}")
    blocks = page.get("blocks", [])
    actions = page.get("actions", []) or []
    if not isinstance(blocks, list):
        return errs + ["page.blocks must be a list"], warns
    if not isinstance(actions, list):
        return errs + ["page.actions must be a list"], warns

    ids = [b.get("id") for b in blocks]
    if len(ids) != len(set(ids)):
        errs.append("duplicate block ids")
    action_ids = {a.get("id") for a in actions}
    if len(action_ids) != len(actions):
        errs.append("duplicate action ids")

    sources: dict[Any, dict] = {}
    if config is not None:
        sources = {s.get("id"): s for s in config.get("spreadsheets", []) if not s.get("deleted")}
        page_ids = {p.get("id") for p in config.get("pages", []) if not p.get("deleted_at")}
    known_components = set(catalog().get("blocks", {})) | EXTRA_COMPONENTS
    new_layout = bool(page.get("newLayoutSystem"))
    containers = {b.get("id") for b in blocks if b.get("componentId") in ("Row", "Column", "Layout")}

    group_ids = {g.get("id") for g in ((config or {}).get("app") or {}).get("user_groups") or []}

    def check_groups(tag: str, obj: dict) -> None:
        if "userGroupPermissions" in obj:
            warns.append(f"{tag}: userGroupPermissions is only the editor's field name; the stored key is "
                         "userGroups: [group ids] (set_page_access)")
        ug = obj.get("userGroups")
        if ug is None:
            return
        if not isinstance(ug, list):
            errs.append(f"{tag}: userGroups must be a list of user group ids")
        elif config is not None:
            missing = [g for g in ug if g not in group_ids]
            if missing:
                warns.append(f"{tag}: userGroups {missing} are not user groups of the app (ignored at runtime)")

    check_groups("page", page)
    check_conditions("page displayConditions", page.get("displayConditions"), errs, warns)

    for b in blocks:
        bid, comp = b.get("id"), b.get("componentId")
        tag = f"block {bid} ({comp})"
        check_groups(tag, b)
        check_block_conditions(tag, b, errs, warns)
        opened = open_permissions(b)
        if opened and sources and not page.get("requireLogin") and b.get("spreadsheet") in sources \
                and sources[b["spreadsheet"]].get("allow_public_access"):
            warns.append(f"{tag}: on this public page anyone can {' and '.join(opened)} records in the detail view "
                         "(showEdit / showDelete default to true): set permissions={'edit': False, 'delete': False} "
                         "or conditions")
        ds_ref = b.get("spreadsheet")
        if (sources and not page.get("requireLogin") and ds_ref in sources
                and not sources[ds_ref].get("allow_public_access")
                and comp not in ("QuoteCalculator",) and not (comp == "Form" and b.get("mode", "create") == "create")):
            warns.append(f"{tag}: the page is public but data source {ds_ref} ('{sources[ds_ref].get('title')}') "
                         "is not: signed-out visitors will see no data. Use set_data_source_options("
                         "allow_public_access=True) or requireLogin")
        if not isinstance(bid, int):
            errs.append(f"{tag}: id must be an integer")
        if not comp:
            errs.append(f"block {bid} has no componentId")
            continue
        if known_components and comp not in known_components:
            errs.append(f"{tag}: unknown componentId. See block_reference()")
        for ref in ("parent", "layoutParent"):
            if b.get(ref) is not None and b[ref] not in ids:
                errs.append(f"{tag}: {ref}={b[ref]} does not exist")
        if new_layout and b.get("layoutParent") is not None and b["layoutParent"] not in containers:
            warns.append(f"{tag}: layoutParent={b['layoutParent']} is not a Row/Column")
        if new_layout and b.get("gridPosition"):
            warns.append(f"{tag}: gridPosition belongs to the old layout; with newLayoutSystem use columnSpan/rowSpan")
        cs = b.get("columnSpan")
        if cs is not None and not (isinstance(cs, int) and 1 <= cs <= 4):
            warns.append(f"{tag}: columnSpan={cs!r} outside 1-4")
        for ref in ACTION_REF_PROPS:
            v = b.get(ref)
            if isinstance(v, int) and v not in action_ids:
                errs.append(f"{tag}: {ref}={v} does not point to any action in page.actions")
        rca = b.get("recordClickAction")
        if rca is not None and rca not in ("default", "custom", "action", "none"):
            warns.append(f"{tag}: recordClickAction={rca!r}: the live app treats it as 'default' (detail view); for "
                         "steps use recordClickAction 'action' + customRecordClickAction <action id> (onRecordClick)")
        elif rca == "action" and not isinstance(b.get("customRecordClickAction"), int):
            errs.append(f"{tag}: recordClickAction 'action' needs customRecordClickAction (an action id)")
        # Menu items and TextButtonRow buttons point to page actions too (TextButtonRow shows the action's label)
        for it in (b.get("items") or []) if comp == "Menu" else []:
            if isinstance(it, dict) and isinstance(it.get("clickAction"), int) and it["clickAction"] not in action_ids:
                errs.append(f"{tag}: menu item {it.get('label')!r} clickAction={it['clickAction']} is not an action")
        for it in (b.get("actions") or []) if comp == "TextButtonRow" else []:
            if isinstance(it, dict) and it.get("value") not in action_ids:
                errs.append(f"{tag}: button value={it.get('value')!r} is not an action id (the button text is "
                            "that action's label)")
        if catalog().get("blocks", {}).get(comp, {}).get("properties"):
            unknown = sorted(set(b) - _known_props(comp))
            if unknown:
                warns.append(f"{tag}: properties not seen in the editor panel: {', '.join(unknown[:8])}")
        if config is not None and b.get("spreadsheet") is not None:
            src = sources.get(b["spreadsheet"])
            if src is None:
                errs.append(f"{tag}: spreadsheet={b['spreadsheet']} is not a data source of the app")
            else:
                headers = set(src.get("headers") or []) | {"frontly_id", "frontly_data"}
                used = set()
                for key in ("fieldData", "columnData"):
                    used |= set((b.get(key) or {}).get("order") or [])
                for key in ("field", "labelKey", "valueKey", "groupByColumn", "groupByField",
                            "leftContent", "rightContent", "sortingColumn", "defaultSortColumn"):
                    if isinstance(b.get(key), str) and b[key]:
                        used.add(b[key])
                missing = sorted(u for u in used if u not in headers and "__" not in u)
                rel_prefixes = {r.get("relationId") or r.get("column2")
                                for r in (config.get("app") or {}).get("data_relations") or []
                                if r.get("sheet2") == b["spreadsheet"]}
                bad_rel = sorted(u for u in used if "__" in u and u.split("__", 1)[0] not in rel_prefixes)
                if bad_rel:
                    warns.append(f"{tag}: relation columns {', '.join(bad_rel[:5])} need a data relation with "
                                 f"'{src.get('title')}' as child (set_relations)")
                cd = b.get("columnData") or {}
                listed_all = set(cd.get("order") or []) >= {h for h in headers if h not in ("frontly_id", "frontly_data")}
                if comp in ("Table", "DataGrid") and cd.get("order") and not listed_all and not any(
                        v.get("active") is False for v in (cd.get("config") or {}).values() if isinstance(v, dict)):
                    warns.append(f"{tag}: columnData.order does not hide other columns; use the `columns` "
                                 "shorthand (or set config.<field>.active=false)")
                if headers - {"frontly_id", "frontly_data"} and missing:
                    warns.append(f"{tag}: fields not in '{src.get('title')}': {', '.join(missing[:8])}")

        if comp == "Custom" and config is not None:
            cbs = {c.get("id"): c for c in config.get("custom_blocks") or []}
            cb = cbs.get(b.get("customBlock"))
            if cb is None:
                errs.append(f"{tag}: customBlock={b.get('customBlock')!r} is not a custom block of the app "
                            "(list_custom_blocks)")
            elif not cb.get("reusable"):
                warns.append(f"{tag}: custom block {cb.get('name')!r} is standard: Frontly copies standard blocks "
                             "into the page; place reusable or repeating ones")
            elif cb.get("repeating") and not b.get("spreadsheet"):
                errs.append(f"{tag}: repeating custom block {cb.get('name')!r} needs a spreadsheet (data source)")
        if comp == "QuoteCalculator":
            for i, f in enumerate(b.get("inputs") or []):
                _check_field(f"{tag} input {f.get('label') or i}", f, errs, warns, quote=True)
            for i, r in enumerate(b.get("results") or []):
                if not CELL_RE.match(str(r.get("cell", ""))):
                    errs.append(f"{tag} result {r.get('label') or i}: cell {r.get('cell')!r} is not a cell like N4")
        if comp == "Form":
            cfg = (b.get("fieldData") or {}).get("config") or {}
            for key, f in cfg.items():
                if isinstance(f, dict) and f.get("active", True) is not False:
                    _check_field(f"{tag} field {key}", f, errs, warns)

    known_steps = set(catalog().get("actions", {})) | {"GOOGLE", "CSV_DOWNLOAD", "OPEN_AI"}
    for a in actions:
        steps = a.get("steps", []) or []
        sids = {s.get("id") for s in steps}
        for s in steps:
            t = s.get("type")
            tag = f"action {a.get('id')} step {s.get('id')} ({t})"
            if known_steps and t not in known_steps:
                warns.append(f"{tag}: unknown step type")
            if s.get("parent") is not None and s["parent"] not in sids:
                errs.append(f"{tag}: parent={s['parent']} does not exist")
            if config is not None and t == "NAVIGATE" and s.get("destination", "page") == "page":
                if s.get("page") is not None and s["page"] not in page_ids:
                    warns.append(f"{tag}: page={s['page']} is not an active page of the app")
            if config is not None and t == "GOOGLE" and s.get("spreadsheet") is not None \
                    and s["spreadsheet"] not in sources:
                errs.append(f"{tag}: spreadsheet={s['spreadsheet']} is not a data source of the app")
            if t == "MODAL" and s.get("action", "show") == "show":
                cbs = {c.get("id") for c in (config or {}).get("custom_blocks") or []}
                if not s.get("blockId"):
                    errs.append(f"{tag}: a MODAL shows a custom block: set blockId (app custom_blocks)")
                elif config is not None and s["blockId"] not in cbs:
                    warns.append(f"{tag}: blockId={s['blockId']} is not a custom block of the app")
            if t == "FORM_VALUES" and not s.get("clear") and not s.get("blocks"):
                warns.append(f"{tag}: FORM_VALUES needs blocks=[ids of the Form or input blocks] to set values")
            check_conditions(f"{tag} run conditions", s.get("conditions"), errs, warns)
            if INCREMENT_PIPE_RE.search(json.dumps(s)):
                warns.append(f"{tag}: '| increment' is not Frontly syntax; write {{{{ localState.n.increment.1 }}}}")
    return errs, warns
