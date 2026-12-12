"""scaffold_crud: list, detail and form pages plus navigation for one data source, in one call.

Pages (routes from ``route``, default the data source title):

- ``<route>``: title, a "New ..." button (if create is allowed) and a Table (or repeating cards); a click on a record
  opens the detail page with ``?id={{ record.frontly_id }}``. The list's own detail view is read-only.
- ``<route>-detail``: an InfoList of the record ``{{ params.id }}``, "Back", "Edit" (if edit is allowed) and "Delete"
  (if delete is allowed: a GOOGLE delete step, then back to the list).
- ``<route>-form``: two Forms switched by a display condition on ``{{ params.id }}``: create (no id) and edit
  (``rowId = {{ params.id }}``); after saving, a notification and back to the list.

The list page is added to the navigation; detail and form are hidden from it. With ``groups`` every page is limited
to those user groups (and needs login). Relation columns (``Project__Client``) can be listed in ``columns``.
"""
from __future__ import annotations

import copy
import re
from typing import Any


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "records"


def _singular(title: str) -> str:
    t = title.strip()
    if t.lower().endswith("ies"):
        return t[:-3] + "y"
    if t.lower().endswith("s") and not t.lower().endswith("ss"):
        return t[:-1]
    return t


def crud_layouts(ds: dict, title: str, route: str, columns: list, fields: list, allow: dict,
                 filters: dict | None, view: str, card_block: str | None) -> dict[str, tuple[str, list]]:
    """Layouts of the three pages (pure). Navigation targets are routes, resolved by compose."""
    ds_id = ds["id"]
    one = _singular(title)
    detail, form = f"{route}-detail", f"{route}-form"
    read_only = {"create": False, "edit": False, "delete": False}
    list_block: dict[str, Any]
    if view == "cards":
        list_block = {"custom_block": card_block, "label": title, "spreadsheet": ds_id, "resultsPerPage": 12,
                      "showSearch": True, "showCreate": False}
    else:
        list_block = {"componentId": "Table", "label": title, "spreadsheet": ds_id, "columns": columns,
                      "showSearch": True, "showCreate": False, "resultsPerPage": 20, "permissions": read_only,
                      "onRecordClick": {"navigate": detail, "params": {"id": "{{ record.frontly_id }}"}}}
    if filters:
        list_block["filters"] = filters
    header = [{"componentId": "RichText", "content": f"<h1>{title}</h1>"}]
    if allow.get("create"):
        header = [{"row": [header[0], {"componentId": "Button", "text": f"New {one.lower()}", "icon": "FiPlus",
                                       "onClick": {"navigate": form}}],
                   "label": "Header", "horizontalAlignment": "space-between", "verticalAlignment": "center"}]
    detail_buttons = [{"componentId": "Button", "text": "Back", "type": "basic", "icon": "FiArrowLeft",
                       "onClick": {"navigate": route}}]
    if allow.get("edit"):
        detail_buttons.append({"componentId": "Button", "text": "Edit", "icon": "FiEdit",
                               "onClick": {"navigate": form, "params": {"id": "{{ params.id }}"}}})
    if allow.get("delete"):
        detail_buttons.append({"componentId": "Button", "text": "Delete", "type": "basic", "icon": "FiTrash",
                               "onClick": [{"type": "GOOGLE", "spreadsheet": ds_id, "actionType": "delete",
                                            "rowId": "{{ params.id }}", "successNotificationText": f"{one} deleted"},
                                           {"navigate": route}]})
    saved = [{"notify": f"{one} saved"}, {"navigate": route}]
    layouts = {
        route: (title, header + [list_block]),
        detail: (f"{one} details", [
            {"componentId": "RichText", "content": f"<h1>{one}</h1>"},
            {"componentId": "InfoList", "label": one, "spreadsheet": ds_id, "rowId": "{{ params.id }}",
             "fields": fields},
            {"row": detail_buttons, "label": "Buttons"},
        ]),
    }
    if allow.get("create") or allow.get("edit"):
        blocks = [{"componentId": "RichText", "content": f"<h1>{one}</h1>"}]
        if allow.get("create"):
            blocks.append({"componentId": "Form", "label": f"New {one.lower()}", "spreadsheet": ds_id,
                           "mode": "create", "fields": fields, "submitText": "Create",
                           "show_if": ["{{ params.id }}", "not exists"], "onSubmit": saved})
        if allow.get("edit"):
            blocks.append({"componentId": "Form", "label": f"Edit {one.lower()}", "spreadsheet": ds_id,
                           "mode": "edit", "rowId": "{{ params.id }}", "fields": fields,
                           "submitText": "Save", "show_if": ["{{ params.id }}", "exists"], "onSubmit": saved})
        blocks.append({"componentId": "Button", "text": "Cancel", "type": "basic", "onClick": {"navigate": route}})
        layouts[form] = (f"{one} form", blocks)
    return layouts


class ScaffoldMixin:
    """Methods mixed into ``frontly.client.Frontly``."""

    def scaffold_crud(self, app_id: int, data_source: Any, title: str | None = None, route: str | None = None,
                      columns: list | None = None, fields: list | None = None, allow: dict | None = None,
                      groups: list | None = None, require_login: bool = True, filters: dict | None = None,
                      view: str = "table", theme: str | None = "modern-light", navigation: bool = True,
                      update_existing: bool = False, dry_run: bool = False) -> dict:
        """List, detail and form pages for one data source, with navigation and access. See the module doc.

        allow: {"create": True, "edit": True, "delete": False} by default. view: "table" or "cards" (a repeating
        custom block "<title> card" with the first three columns). Pages whose route already exists are refused
        unless update_existing=True (they are then rebuilt)."""
        from .client import FrontlyError
        from .compose import compose
        from .shorthand import expand_page
        from .validate import validate_page

        if view not in ("table", "cards"):
            raise FrontlyError("view must be 'table' or 'cards'")
        ds = self._source(app_id, data_source, fresh=True)
        headers = [h for h in ds.get("headers") or [] if h not in ("frontly_id", "frontly_data")]
        title = title or ds.get("title") or "Records"
        route = route or _slug(title)
        columns = columns or headers[:6]
        fields = fields or headers
        allow = {"create": True, "edit": True, "delete": False, **(allow or {})}
        rel_cols = {c for r in self.list_relations(app_id) if r.get("sheet2") == ds["id"]
                    for c in r["relation_columns"]}
        for c in [c if isinstance(c, str) else c.get("key") for c in columns + fields]:
            if c not in headers and c not in rel_cols:
                raise FrontlyError(f"{c!r} is not a column of '{ds.get('title')}' (or one of its relation columns)")
        if any((c if isinstance(c, str) else c.get("key")) in rel_cols for c in fields):
            raise FrontlyError("relation columns can be shown in `columns`, not edited in `fields`")
        group_ids = self.group_ids(app_id, groups) if groups else []
        card_name = f"{title} card"
        cfg = copy.deepcopy(self.config(app_id, fresh=True))
        if view == "cards":
            existing_cb = next((c for c in cfg.get("custom_blocks") or [] if c.get("name") == card_name), None)
            if existing_cb is None:
                cfg.setdefault("custom_blocks", []).append({"id": -9, "name": card_name, "reusable": True,
                                                            "repeating": True})
        layouts = crud_layouts(ds, title, route, columns, fields, allow, filters, view, card_name)
        pages = {p.get("route"): p for p in cfg.get("pages", []) if not p.get("deleted_at")}
        clash = [r for r in layouts if r in pages]
        if clash and not update_existing:
            raise FrontlyError(f"routes already used: {clash}; pick another route or update_existing=True "
                               "(rebuilds those pages)")
        for i, r in enumerate(layouts):  # placeholder pages so compose can resolve the routes in the dry run
            if r not in pages:
                cfg["pages"].append({"id": -1 - i, "name": layouts[r][0], "route": r})
        report: dict[str, Any] = {"pages": {}, "dry_run": dry_run}
        for r, (name, layout) in layouts.items():
            blocks, actions = compose(layout, cfg)
            page = expand_page({"id": pages[r]["id"] if r in pages else 1, "name": name, "route": r,
                                "newLayoutSystem": True, "requireLogin": require_login or bool(group_ids),
                                "published": True, "blocks": blocks, "actions": actions}, cfg)
            errs, warns = validate_page(page, cfg)
            if errs:
                raise FrontlyError(f"page {r}: " + "; ".join(errs))
            report["pages"][r] = {"name": name, "blocks": len(blocks), "actions": len(actions),
                                  "warnings": warns, "exists": r in pages}
        report["navigation"] = {"shown": [route], "hidden": [r for r in layouts if r != route]} if navigation \
            else None
        report["access"] = {"groups": groups or [], "require_login": require_login or bool(group_ids)}
        if dry_run:
            if view == "cards":
                report["custom_block"] = card_name
            return report

        # ---- write
        if view == "cards":
            first = [c if isinstance(c, str) else c.get("key") for c in columns][:3]
            card = [{"column": [{"componentId": "Text", "text": f"{{{{ record.{first[0]} }}}}", "fontSize": 16,
                                 "fontWeight": 600}] +
                     [{"componentId": "Text", "text": " · ".join(f"{{{{ record.{c} }}}}" for c in first[1:])}]}]
            if any(c.get("name") == card_name for c in self.list_custom_blocks(app_id)):
                report["custom_block"] = self.update_custom_block(app_id, card_name, layout=card)
            else:
                report["custom_block"] = self.create_custom_block(app_id, card_name, layout=card, kind="repeating",
                                                                  description=f"Card of the {title} list")
        ids = {}
        for r, (name, _) in layouts.items():
            ids[r] = pages[r]["id"] if r in pages else self.create_page(app_id, name, r)["id"]
        for r, (name, layout) in layouts.items():
            res = self.compose_page(app_id, ids[r], layout, theme=theme,
                                    page_props={"name": name, "requireLogin": require_login or bool(group_ids),
                                                "published": True})
            if group_ids:
                res = self.set_page_access(app_id, ids[r], group_ids)
            report["pages"][r].update({"id": ids[r], "saved": res.get("saved", False)})
        if navigation:
            nav = ((self.config(app_id, fresh=True).get("app") or {}).get("navigation") or {})
            hidden = {o.get("value") for o in nav.get("pageOrder") or [] if o.get("hidePage")}
            hidden |= {ids[r] for r in layouts if r != route}
            hidden.discard(ids[route])
            report["navigation"]["saved"] = self.set_navigation(app_id, hidden=sorted(hidden)).get("saved")
        report["dry_run"] = False
        return report
