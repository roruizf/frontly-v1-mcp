"""Compose a whole page from a compact layout (ids, Rows/Columns, layoutParent and actions are generated).

Layout = list of items, top to bottom:

- a block dict (no ``id`` needed)                    -> top-level block
- ``{"row": [items...], ...row props}``               -> Row; children share the width (fillRemainingSpace)
- ``{"column": [items...], ...column props}``         -> Column
  (rows/columns nest)

Action shorthands on any block (turned into ``page.actions`` + the right reference):

- ``onClick``       -> ``clickAction``        (Button, Text, Stat, Icon, Image, Row, Column...)
- ``onRecordClick`` -> ``recordClickAction``  (Table, Grid, Kanban, Calendar...): "default" (detail view), "none",
  or steps, saved as ``recordClickAction: "action"`` + ``customRecordClickAction: <action id>`` (the live app treats
  any other value as "default"; ``{{ record.x }}`` is available in the steps)
- ``onSubmit``      -> ``submitAction``       (Form)

A string ("default", "none") or an int (existing action id) is passed through unchanged.

The value is one step or a list of steps (chained: each step's parent is the previous one). Step shorthands:

- ``{"navigate": <page id | route | page name>, "params": {"k": "{{ record.x }}"}}``
- ``{"url": "https://...", "newWindow": true}``
- ``{"notify": "text", "error": false}``
- ``{"refresh": [block ids]}`` / ``{"logout": true}``
- ``{"modal": <custom block id or name>}`` (MODAL step showing a custom block) / ``{"close_modal": true}``
- any full step dict with ``type`` (see block_reference("NAVIGATE") etc.)

Block shorthands ``columns`` / ``fields`` / ``filters`` / ``show_if`` / ``permissions`` (frontly.shorthand) also
work inside the layout. ``{"custom_block": <id or name>, ...}`` places a reusable or repeating custom block
(``componentId: Custom``; a repeating one also takes ``spreadsheet``, ``resultsPerPage``, ``showSearch``...).
"""
from __future__ import annotations

import copy
from typing import Any

ACTION_KEYS = {"onClick": "clickAction", "onRecordClick": "recordClickAction", "onSubmit": "submitAction"}
CONTAINERS = {"row": "Row", "column": "Column"}


class ComposeError(ValueError):
    pass


def _resolve_page(ref: Any, config: dict | None) -> Any:
    if isinstance(ref, int) or config is None:
        return ref
    pages = [p for p in config.get("pages", []) if not p.get("deleted_at")]
    for p in pages:
        if ref in (p.get("route"), p.get("name"), str(p.get("id"))):
            return p["id"]
    raise ComposeError(f"navigate: no page with route/name {ref!r}")


def _step(s: Any, config: dict | None) -> dict:
    if not isinstance(s, dict):
        raise ComposeError(f"invalid step {s!r}")
    if "run_if" in s and "type" not in s:  # keep the run condition on a shorthand step
        st = _step({k: v for k, v in s.items() if k != "run_if"}, config)
        st["run_if"] = s["run_if"]
        return st
    if "type" in s:
        return dict(s)
    if "navigate" in s:
        st = {"type": "NAVIGATE", "destination": "page", "page": _resolve_page(s["navigate"], config)}
        if s.get("params"):
            st["urlParams"] = [{"key": k, "value": v} for k, v in s["params"].items()]
        return st
    if "url" in s:
        return {"type": "NAVIGATE", "destination": "url", "externalLink": s["url"],
                "openNewWindow": bool(s.get("newWindow", False))}
    if "notify" in s:
        return {"type": "NOTIFICATION", "text": s["notify"],
                "notificationType": "ERROR" if s.get("error") else "SUCCESS"}
    if "refresh" in s:
        return {"type": "REFRESH_BLOCKS", "blocks": list(s["refresh"])}
    if s.get("logout"):
        return {"type": "LOGOUT"}
    if "modal" in s:
        from .customblocks import resolve
        cb = resolve(config, s["modal"]) if config is not None else {"id": s["modal"], "name": str(s["modal"])}
        return {"type": "MODAL", "action": "show", "modalStyle": s.get("style", "modal"),
                "label": s.get("label", cb.get("name")), "blockId": cb["id"]}
    if s.get("close_modal"):
        return {"type": "MODAL", "action": "hide"}
    raise ComposeError(f"unknown step shorthand {s!r}")


class _Builder:
    def __init__(self, config: dict | None, start_block: int = 1, start_action: int = 1):
        self.config = config
        self.blocks: list[dict] = []
        self.actions: list[dict] = []
        self.next_block = start_block
        self.next_action = start_action

    def action(self, steps: Any, label: str) -> int:
        steps = steps if isinstance(steps, list) else [steps]
        out, prev = [], None
        for i, s in enumerate(steps, start=1):
            st = _step(s, self.config)
            st.setdefault("id", i)
            st.setdefault("parent", prev)
            prev = st["id"]
            out.append(st)
        aid = self.next_action
        self.next_action += 1
        self.actions.append({"id": aid, "label": label, "steps": out})
        return aid

    def add(self, item: dict, parent: int | None) -> None:
        if not isinstance(item, dict):
            raise ComposeError(f"layout items must be dicts, got {item!r}")
        kind = next((k for k in CONTAINERS if k in item), None)
        b = copy.deepcopy({k: v for k, v in item.items() if k != kind})
        if kind:
            b["componentId"] = CONTAINERS[kind]
            b.setdefault("gap", 20)
            b.setdefault("horizontalAlignment", "flex-start")
            b.setdefault("verticalAlignment", "flex-start")
            if kind == "row":
                b.setdefault("flexWrap", False)
        if "custom_block" in b:
            from .customblocks import kind_of, resolve
            cb = resolve(self.config, b.pop("custom_block")) if self.config is not None else None
            if cb is not None and kind_of(cb) == "standard":
                raise ComposeError(f"custom block {cb.get('name')!r} is standard (a template or modal content): "
                                   "only reusable or repeating custom blocks are placed on pages")
            b["componentId"] = "Custom"
            b["customBlock"] = cb["id"] if cb else b.get("customBlock")
            b.setdefault("label", cb.get("name") if cb else "Custom block")
        if not b.get("componentId"):
            raise ComposeError(f"block without componentId: {item!r}")
        b["id"] = b.get("id") or self.next_block
        self.next_block = max(self.next_block, b["id"]) + 1
        b["layoutParent"] = parent
        b.setdefault("columnSpan", 4 if parent is None else 1)
        b.setdefault("rowSpan", 1)
        if parent is not None:
            b.setdefault("fillRemainingSpace", True)
        for short, full in ACTION_KEYS.items():
            if short in b:
                v = b.pop(short)
                # "default" / "none" / an existing action id are passed through as they are
                if short == "onRecordClick":
                    if isinstance(v, str):
                        b[full] = v
                    else:
                        b[full] = "action"
                        b["customRecordClickAction"] = v if isinstance(v, int) else \
                            self.action(v, f"{b.get('label') or b['componentId']} {short}")
                    continue
                b[full] = v if isinstance(v, (str, int)) else \
                    self.action(v, f"{b.get('label') or b['componentId']} {short}")
        self.blocks.append(b)
        for child in (item.get(kind) or []) if kind else []:
            self.add(child, b["id"])


def compose(layout: list, config: dict | None = None) -> tuple[list[dict], list[dict]]:
    """Return (blocks, actions) for a layout. Pure function."""
    bld = _Builder(config)
    for item in layout:
        bld.add(item, None)
    ids = [b["id"] for b in bld.blocks]
    if len(ids) != len(set(ids)):
        raise ComposeError("duplicate block ids in layout")
    return bld.blocks, bld.actions
