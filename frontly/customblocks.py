"""Custom blocks of Frontly V1: list, create, edit, delete, and use them on pages and in modals.

Read from the editor bundle (main.6940c693.js) and checked on the demo app:

- ``config.custom_blocks = [{id, name, description, reusable, repeating, blocks, actions, original_id}]``.
- create: ``POST /custom_blocks/ {config: {name, description, reusable, repeating, blocks, actions}}`` -> the block;
  edit: ``PATCH /custom_blocks/<id>/ {...block, blocks, actions}``; delete: ``DELETE /custom_blocks/<id>/``;
  duplicate: ``POST /custom_blocks/duplicate/<id>/``.
- Three kinds, fixed at creation: **standard** (a template: the editor copies its blocks into the page; also the
  content of a ``MODAL`` step, ``blockId``), **reusable** (placed as ``{componentId: "Custom", customBlock: id}``;
  edits show everywhere), **repeating** (reusable + a data source: drawn once per record, with
  ``{{ record.<column> }}``, ``resultsPerPage``, ``showSearch``, ``showCreate``).
- Inside, blocks use the new layout (``layoutParent``); the first block is usually a ``Column``.
"""
from __future__ import annotations

import copy
from typing import Any

KINDS = {"standard": (False, False), "reusable": (True, False), "repeating": (True, True)}


def kind_of(cb: dict) -> str:
    return "repeating" if cb.get("repeating") else "reusable" if cb.get("reusable") else "standard"


def resolve(config: dict | None, ref: Any) -> dict:
    """A custom block by id or name."""
    from .client import FrontlyError
    blocks = (config or {}).get("custom_blocks") or []
    for cb in blocks:
        if ref in (cb.get("id"), str(cb.get("id"))) or (isinstance(ref, str) and ref.strip().lower()
                                                        == str(cb.get("name", "")).strip().lower()):
            return cb
    raise FrontlyError(f"no custom block {ref!r}; custom blocks: {[c.get('name') for c in blocks]}")


def usage(config: dict, cb_id: int) -> list[str]:
    """Pages that show the custom block (Custom blocks and MODAL steps)."""
    out = []
    for p in config.get("pages", []):
        if p.get("deleted_at"):
            continue
        if any(b.get("componentId") == "Custom" and b.get("customBlock") == cb_id for b in p.get("blocks") or []) \
                or any(s.get("type") == "MODAL" and s.get("blockId") == cb_id
                       for a in p.get("actions") or [] for s in a.get("steps") or []):
            out.append(p.get("route"))
    return out


class CustomBlocksMixin:
    """Methods mixed into ``frontly.client.Frontly``."""

    created_custom_blocks: set

    def list_custom_blocks(self, app_id: int) -> list[dict]:
        cfg = self.config(app_id)
        return [{"id": cb.get("id"), "name": cb.get("name"), "kind": kind_of(cb),
                 "description": cb.get("description"), "blocks": len(cb.get("blocks") or []),
                 "used_on": usage(cfg, cb.get("id"))} for cb in cfg.get("custom_blocks") or []]

    def get_custom_block(self, app_id: int, ref: Any) -> dict:
        return copy.deepcopy(resolve(self.config(app_id), ref))

    def _cb_content(self, app_id: int, layout: list | None, blocks: list | None,
                    actions: list | None) -> tuple[list, list, list[str], list[str]]:
        """Blocks and actions from a compact layout (compose) or full lists; validated like a page."""
        from .client import FrontlyError
        from .compose import compose
        from .shorthand import expand_page
        from .validate import validate_page

        cfg = self.config(app_id)
        if layout is not None:
            blocks, actions = compose(layout, cfg)
        if not blocks:
            raise FrontlyError("a custom block needs blocks (layout or blocks)")
        page = expand_page({"id": 0, "name": "custom block", "route": "custom-block", "newLayoutSystem": True,
                            "requireLogin": True, "blocks": blocks, "actions": actions or []}, cfg)
        errs, warns = validate_page(page, cfg)
        return page["blocks"], page["actions"], errs, warns

    def create_custom_block(self, app_id: int, name: str, layout: list | None = None, kind: str = "standard",
                            description: str = "", blocks: list | None = None, actions: list | None = None,
                            dry_run: bool = False) -> dict:
        from .client import FrontlyError
        if kind not in KINDS:
            raise FrontlyError(f"kind must be one of {sorted(KINDS)}")
        if any(str(c.get("name", "")).strip().lower() == name.strip().lower()
               for c in self.config(app_id, fresh=True).get("custom_blocks") or []):
            raise FrontlyError(f"a custom block named {name!r} exists: use update_custom_block")
        blocks, actions, errs, warns = self._cb_content(app_id, layout, blocks, actions)
        if errs:
            raise FrontlyError("Invalid custom block: " + "; ".join(errs))
        reusable, repeating = KINDS[kind]
        conf = {"name": name, "description": description, "reusable": reusable, "repeating": repeating,
                "blocks": blocks, "actions": actions}
        if dry_run:
            return {"dry_run": True, "would_create": conf, "warnings": warns}
        self.backup(app_id, "before-create-custom-block")
        r = self.request("POST", "/custom_blocks/", app_id=app_id, json_body={"config": conf})
        self._invalidate(app_id)
        if isinstance(r, dict) and isinstance(r.get("id"), int):
            self.created_custom_blocks.add(r["id"])
        return {"created": {"id": (r or {}).get("id"), "name": name, "kind": kind}, "warnings": warns}

    def update_custom_block(self, app_id: int, ref: Any, layout: list | None = None, blocks: list | None = None,
                            actions: list | None = None, name: str | None = None, description: str | None = None,
                            dry_run: bool = False) -> dict:
        """Replace the content (layout or blocks/actions) and/or rename. The kind cannot change."""
        from .client import FrontlyError
        from .shorthand import page_diff
        cur = copy.deepcopy(resolve(self.config(app_id, fresh=True), ref))
        new = dict(cur)
        warns: list[str] = []
        if layout is not None or blocks is not None:
            nb, na, errs, warns = self._cb_content(app_id, layout, blocks, actions)
            if errs:
                raise FrontlyError("Invalid custom block: " + "; ".join(errs))
            new.update({"blocks": nb, "actions": na})
        if name is not None:
            new["name"] = name
        if description is not None:
            new["description"] = description
        diff = page_diff(cur, new)
        if dry_run or new == cur:
            return {"dry_run": dry_run, "id": cur["id"], "diff": diff, "warnings": warns}
        self.backup(app_id, f"before-update-custom-block-{cur['id']}")
        self.request("PATCH", f"/custom_blocks/{cur['id']}/", app_id=app_id, json_body=new)
        self._invalidate(app_id)
        return {"saved": True, "id": cur["id"], "diff": diff, "warnings": warns}

    def delete_custom_block(self, app_id: int, ref: Any, confirm_name: str | None = None,
                            dry_run: bool = False) -> dict:
        """Delete a custom block (irreversible). Refused while a page uses it; only blocks created in this
        session, or with confirm_name equal to its exact name (with the owner's approval)."""
        from .client import FrontlyError
        cfg = self.config(app_id, fresh=True)
        cb = resolve(cfg, ref)
        used = usage(cfg, cb["id"])
        if used:
            raise FrontlyError(f"custom block {cb['name']!r} is used on pages {used}: remove it there first")
        if cb["id"] not in self.created_custom_blocks and confirm_name != cb.get("name"):
            raise FrontlyError(f"custom block {cb['name']!r} was not created in this session: pass confirm_name "
                               "with its exact name (only with the owner's permission)")
        if dry_run:
            return {"dry_run": True, "would_delete": {"id": cb["id"], "name": cb.get("name")}}
        self.backup(app_id, f"before-delete-custom-block-{cb['id']}")
        self.request("DELETE", f"/custom_blocks/{cb['id']}/", app_id=app_id)
        self._invalidate(app_id)
        self.created_custom_blocks.discard(cb["id"])
        return {"deleted": {"id": cb["id"], "name": cb.get("name")}}
