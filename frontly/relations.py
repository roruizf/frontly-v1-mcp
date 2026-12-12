"""Data relations and refreshing a data source's fields (Frontly V1).

Read from the editor bundle (main.6940c693.js), Settings › Data Relations (``V2r``) and the data source page:

- ``app.data_relations = [{id, sheet1, sheet2, column1, column2, relationId, display_column}]``, saved whole with
  ``POST /app_settings/ {data_relations}``. ``sheet1`` is the **parent** (e.g. Projects), ``sheet2`` the **child**
  (e.g. Tasks); a child row belongs to the parent row whose ``column1`` equals the child's ``column2``.
  ``display_column`` is the parent column shown instead of the raw value (forms show a dropdown of parents).
- The child then has **relation columns** ``<relationId or column2>__<parent column>`` (``Project__Client``) for
  tables, cards and ``{{ record.Project__Client }}``.
- "Refresh Fields": ``POST /google_sheets/ {method: GET_ALL, refresh_object: {auto_detect_types,
  disable_new_fields}}``. Verified on the demo: **any** ``GET_ALL`` read (a live page loading the block, the dry run
  below) already updates the stored ``headers``; the refresh also gives new columns their field settings
  (``{type: text, componentId: Input, active}``; ``active: false`` with ``disable_new_fields``) and drops removed
  ones. ``auto_detect_types`` (the editor's default) **overwrites** the types and components already set; the tool
  defaults to false, which kept a Select column as it was.
"""
from __future__ import annotations

import copy
from typing import Any


class RelationsMixin:
    """Methods mixed into ``frontly.client.Frontly``."""

    def _source(self, app_id: int, ref: Any, fresh: bool = False) -> dict:
        from .client import FrontlyError
        sources = [s for s in self.config(app_id, fresh=fresh).get("spreadsheets", []) if not s.get("deleted")]
        for s in sources:
            if ref in (s.get("id"), str(s.get("id"))) or (isinstance(ref, str) and ref.strip().lower()
                                                          == str(s.get("title", "")).strip().lower()):
                return s
        raise FrontlyError(f"no data source {ref!r}; sources: {[s.get('title') for s in sources]}")

    def list_relations(self, app_id: int) -> list[dict]:
        """Relations with data source titles and the relation columns they add to the child."""
        cfg = self.config(app_id)
        titles = {s.get("id"): s.get("title") for s in cfg.get("spreadsheets", [])}
        heads = {s.get("id"): s.get("headers") or [] for s in cfg.get("spreadsheets", [])}
        out = []
        for r in (cfg.get("app") or {}).get("data_relations") or []:
            prefix = r.get("relationId") or r.get("column2")
            out.append({**r, "parent": titles.get(r.get("sheet1")), "child": titles.get(r.get("sheet2")),
                        "relation_columns": [f"{prefix}__{h}" for h in heads.get(r.get("sheet1"), [])]})
        return out

    def set_relations(self, app_id: int, relations: list[dict], dry_run: bool = False) -> dict:
        """Define ALL data relations: ``[{"parent": <data source id or title>, "parent_column": "Code",
        "child": ..., "child_column": "Project", "display_column": "Project", "relation_id": optional}]``.
        Items may also use the stored keys (sheet1, column1, sheet2, column2, display_column, relationId).
        Existing relations keep their id (matched by child and child column); left-out ones are removed."""
        from .client import FrontlyError
        app = self.config(app_id, fresh=True).get("app") or {}
        old = list(app.get("data_relations") or [])
        by_key = {(r.get("sheet2"), r.get("column2")): r for r in old}
        next_id = max([int(r["id"]) for r in old if str(r.get("id", "")).isdigit()] + [0]) + 1
        new = []
        for r in relations:
            parent = self._source(app_id, r.get("parent", r.get("sheet1")))
            child = self._source(app_id, r.get("child", r.get("sheet2")))
            if parent["id"] == child["id"]:
                raise FrontlyError("a relation needs two different data sources")
            c1 = r.get("parent_column", r.get("column1", "frontly_id"))
            c2 = r.get("child_column", r.get("column2"))
            disp = r.get("display_column", c1)
            for src, col in ((parent, c1), (child, c2), (parent, disp)):
                if not col or col not in (src.get("headers") or []):
                    raise FrontlyError(f"{col!r} is not a column of '{src.get('title')}' "
                                       f"({src.get('headers')})")
            item = {**by_key.get((child["id"], c2), {}), "sheet1": parent["id"], "column1": c1,
                    "sheet2": child["id"], "column2": c2, "display_column": disp}
            rid = r.get("relation_id", r.get("relationId"))
            if rid:
                item["relationId"] = rid
            item.setdefault("relationId", "")
            if "id" not in item:
                item["id"] = next_id
                next_id += 1
            new.append(item)
        keys = [(x["sheet2"], x["column2"]) for x in new]
        if len(keys) != len(set(keys)):
            raise FrontlyError("two relations use the same child column")
        heads = {s.get("id"): s.get("headers") or [] for s in self.config(app_id).get("spreadsheets", [])}
        cols = {f"{x['sheet2']}": [f"{x.get('relationId') or x['column2']}__{h}" for h in heads.get(x["sheet1"], [])]
                for x in new}
        result = {"data_relations": new, "removed": [r for r in old if (r.get("sheet2"), r.get("column2"))
                                                     not in set(keys)], "relation_columns": cols}
        if dry_run or new == old:
            return {"dry_run": dry_run, **result}
        self.update_app_settings(app_id, {"data_relations": new})
        return {"saved": True, **result}

    def refresh_fields(self, app_id: int, data_source: Any, auto_detect_types: bool = False,
                       disable_new_fields: bool = False, dry_run: bool = False) -> dict:
        """Re-read a Google Sheet's headers after columns were added, renamed or removed in the sheet (the
        editor's "Refresh Fields"). The dry run compares the live headers with the stored ones (its read already
        makes Frontly store the new headers; the refresh adds the new columns' field settings).
        auto_detect_types=True overwrites the column types already set (set_column_types); disable_new_fields=True
        hides new columns from blocks until they are enabled."""
        ds = self._source(app_id, data_source, fresh=True)
        live = self.list_rows(app_id, ds["id"], per_page=1).get("headers") or []
        stored = list(ds.get("headers") or [])
        diff = {"added": [h for h in live if h not in stored], "removed": [h for h in stored if h not in live]}
        if dry_run:
            return {"dry_run": True, "data_source": ds.get("title"), "stored_headers": stored,
                    "live_headers": live, **diff}
        self.backup(app_id, f"before-refresh-fields-{ds['id']}")
        before_types = copy.deepcopy((ds.get("field_data") or {}).get("config") or {})
        self._rows_call(app_id, ds["id"], "GET_ALL", filters=[], pagination={"page": 1, "per_page": 1},
                        refresh_object={"auto_detect_types": auto_detect_types,
                                        "disable_new_fields": disable_new_fields},
                        filters_condition_type="all")
        self._invalidate(app_id)
        after = self._source(app_id, ds["id"], fresh=True)
        after_types = (after.get("field_data") or {}).get("config") or {}
        changed = sorted(k for k in before_types if k in after_types and
                         {x: before_types[k].get(x) for x in ("type", "componentId")} !=
                         {x: after_types[k].get(x) for x in ("type", "componentId")})
        return {"refreshed": ds.get("title"), "headers": after.get("headers"), **diff,
                "types_changed": changed}
