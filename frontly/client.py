"""Unofficial client for the internal API of the Frontly (V1) editor.

Reverse-engineered from the web editor (app.frontly.ai, bundle main.6940c693.js).
Not a public API: it may change or disappear without notice.
"""
from __future__ import annotations

import base64
import copy
import json
import os
import time
from pathlib import Path
from typing import Any

import httpx
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

from .shorthand import expand_page, page_diff
from .customblocks import CustomBlocksMixin
from .relations import RelationsMixin
from .scaffold import ScaffoldMixin
from .translations import TranslationsMixin
from .users import UsersMixin
from .validate import validate_page

def _load_dotenv() -> None:
    """Load FRONTLY_* from .env (project root or cwd) without overriding the environment.

    This keeps the token in a git-ignored file so it never goes through the chat.
    """
    for f in (Path(__file__).resolve().parent.parent / ".env", Path.cwd() / ".env"):
        if not f.is_file():
            continue
        for line in f.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            k, v = k.strip().removeprefix("export ").strip(), v.strip().strip("'\"")
            if k.startswith("FRONTLY_") and k not in os.environ:
                os.environ[k] = v


_load_dotenv()

BASE_URL = os.environ.get(
    "FRONTLY_API_URL", "https://frontly-ai-api-976633662753.us-central1.run.app"
)
DOMAIN = "app.frontly.ai"
# AES-256-ECB key embedded in the editor JS (the function that decrypts /config/).
CONFIG_KEY = bytes.fromhex(
    "1aeb3b4c0fe74e6b4ef85ebdd463f75ffcf9dc3c51871510e89b2b67d52e3270"
)
BACKUP_DIR = Path(os.environ.get("FRONTLY_BACKUP_DIR", "backups"))


class FrontlyError(RuntimeError):
    pass


def decrypt(payload: str) -> Any:
    """Decrypt an encrypted response (base64 of AES-256-ECB + PKCS7) and parse it as JSON."""
    raw = base64.b64decode(payload)
    dec = Cipher(algorithms.AES(CONFIG_KEY), modes.ECB()).decryptor()
    padded = dec.update(raw) + dec.finalize()
    unpadder = padding.PKCS7(128).unpadder()
    data = unpadder.update(padded) + unpadder.finalize()
    return json.loads(data.decode("utf-8"))


def _maybe_decrypt(data: Any) -> Any:
    if isinstance(data, str) and data and not data.lstrip().startswith(("{", "[")):
        try:
            return decrypt(data)
        except Exception:
            return data
    return data


def _env_apps(value: str | None) -> set[int] | None:
    ids = {int(x) for x in (value or "").replace(" ", "").split(",") if x}
    return ids or None


class Frontly(UsersMixin, RelationsMixin, CustomBlocksMixin, ScaffoldMixin, TranslationsMixin):
    def __init__(self, token: str | None = None, timeout: float = 60.0,
                 transport: httpx.BaseTransport | None = None,
                 allowed_apps: set[int] | None = None, read_only: bool | None = None):
        """allowed_apps / read_only default to FRONTLY_ALLOWED_APPS ("12345,67890") and FRONTLY_READONLY ("1").
        They are enforced on every write sent to Frontly; reads are never limited."""
        self.allowed_apps = allowed_apps if allowed_apps is not None else _env_apps(
            os.environ.get("FRONTLY_ALLOWED_APPS"))
        self.read_only = read_only if read_only is not None else (
            os.environ.get("FRONTLY_READONLY", "").lower() in ("1", "true", "yes"))
        self.token = token or os.environ.get("FRONTLY_TOKEN")
        if not self.token:
            raise FrontlyError(
                "Missing token. Set FRONTLY_TOKEN (env or .env) to the value of the "
                "'accessToken' cookie of app.frontly.ai (see README)."
            )
        self.http = httpx.Client(
            base_url=BASE_URL,
            timeout=timeout,
            transport=transport,  # for tests (httpx.MockTransport)
            headers={
                "Authorization": f"Token {self.token}",
                "Content-Type": "application/json",
                "Origin": "https://app.frontly.ai",
                "Referer": "https://app.frontly.ai/",
            },
        )
        self._config_cache: dict[int, tuple[float, dict]] = {}
        self.created_pages: set[int] = set()  # pages created by this client (may be deleted)
        self.created_users: set[int] = set()  # end users created by this client (may be deleted)
        self.created_custom_blocks: set[int] = set()

    def _invalidate(self, app_id: int | None = None) -> None:
        if app_id is None:
            self._config_cache.clear()
        else:
            self._config_cache.pop(app_id, None)

    # ------------------------------------------------------------------ HTTP
    def request(
        self,
        method: str,
        path: str,
        app_id: int | None = None,
        json_body: Any = None,
        params: dict | None = None,
        timeout: float | None = None,
        read_like: bool = False,
    ) -> Any:
        """read_like=True marks a POST that only reads (tab listing, row reads) so the write guard lets it pass."""
        if method != "GET" and not read_like:
            self._guard_write(method, path, app_id)
        q = {"domain": DOMAIN}
        if app_id is not None:
            q["app_id"] = app_id
        if params:
            q.update(params)
        kwargs: dict[str, Any] = {"params": q}
        if json_body is not None:
            kwargs["json"] = json_body
        if timeout is not None:
            kwargs["timeout"] = timeout
        r = self.http.request(method, path, **kwargs)
        if r.status_code in (401, 403):
            raise FrontlyError(
                f"{r.status_code} on {path}: invalid or expired token. "
                "Copy the accessToken cookie again."
            )
        if r.status_code >= 400:
            raise FrontlyError(f"{r.status_code} on {method} {path}: {r.text[:500]}")
        if not r.content:
            return None
        try:
            data = r.json()
        except ValueError:
            return r.text
        data = _maybe_decrypt(data)
        if isinstance(data, dict) and data.get("error"):
            raise FrontlyError(f"{method} {path}: {data['error']}")
        return data

    def _guard_write(self, method: str, path: str, app_id: int | None) -> None:
        if self.read_only:
            raise FrontlyError(f"read-only mode (FRONTLY_READONLY): {method} {path} refused")
        if self.allowed_apps is not None and app_id not in self.allowed_apps:
            what = f"app {app_id}" if app_id is not None else "a write without an app (e.g. creating an app)"
            raise FrontlyError(f"{what} is not in FRONTLY_ALLOWED_APPS {sorted(self.allowed_apps)}: "
                               f"{method} {path} refused")

    # ---------------------------------------------------------------- read
    CONFIG_TTL = float(os.environ.get("FRONTLY_CONFIG_TTL", "60"))

    def config(self, app_id: int, fresh: bool = False) -> dict:
        """Full config of an app: pages, spreadsheets, app, apps, user, ...

        Cached for FRONTLY_CONFIG_TTL seconds (default 60); invalidated after every write.
        fresh=True forces a server read.
        """
        hit = self._config_cache.get(app_id)
        if not fresh and hit and time.time() - hit[0] < self.CONFIG_TTL:
            return hit[1]
        cfg = self.request("GET", "/config/", app_id=app_id)
        if not isinstance(cfg, dict):
            raise FrontlyError("Unexpected /config/ response")
        self._config_cache[app_id] = (time.time(), cfg)
        return cfg

    def list_apps(self, any_app_id: int) -> list[dict]:
        cfg = self.config(any_app_id)
        return [{"id": a.get("id"), "name": a.get("name"), "subdomain": a.get("subdomain")}
                for a in cfg.get("apps", [])]

    def pages(self, app_id: int, fresh: bool = False) -> list[dict]:
        return [p for p in self.config(app_id, fresh=fresh).get("pages", []) if not p.get("deleted_at")]

    def page(self, app_id: int, page_id: int, fresh: bool = False) -> dict:
        """Deep copy of the page (mutating it does not touch the cache)."""
        for p in self.pages(app_id, fresh=fresh):
            if p.get("id") == page_id:
                return copy.deepcopy(p)
        raise FrontlyError(f"Page {page_id} not found in app {app_id}")

    def data_sources(self, app_id: int, sample_rows: int = 0) -> list[dict]:
        out = []
        for s in self.config(app_id).get("spreadsheets", []):
            if s.get("deleted"):
                continue
            d = {k: v for k, v in s.items() if k != "data"}
            if sample_rows:
                d["sample"] = (s.get("data") or [])[:sample_rows]
            out.append(d)
        return out

    def page_history(self, app_id: int, page_id: int) -> Any:
        return self.request("GET", "/page_history/", app_id=app_id, params={"id": page_id})

    # -------------------------------------------------------------- backup
    def backup(self, app_id: int, label: str = "manual") -> Path:
        cfg = self.config(app_id, fresh=True)
        ts = time.strftime("%Y%m%d-%H%M%S")
        d = BACKUP_DIR / str(app_id)
        d.mkdir(parents=True, exist_ok=True)
        f = d / f"{ts}-{label}.json"
        f.write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")
        return f

    def backup_all(self, any_app_id: int) -> list[str]:
        return [str(self.backup(a["id"], "full")) for a in self.list_apps(any_app_id)]

    # --------------------------------------------------------------- write
    def validate_page(self, page: dict, app_id: int | None = None) -> tuple[list[str], list[str]]:
        """(errors, warnings) against the editor catalog and, with app_id, against the app config."""
        cfg = self.config(app_id) if app_id is not None else None
        return validate_page(expand_page(page, cfg), cfg)

    def save_page(self, app_id: int, page: dict, dry_run: bool = False) -> dict:
        """Save the WHOLE page (same as the editor's Save button).

        Validates (errors block, warnings are reported) and backs up the config before writing.
        """
        page = expand_page(page, self.config(app_id))  # shorthands: columns / fields / filters
        errs, warns = self.validate_page(page, app_id)
        if errs:
            raise FrontlyError("Invalid page: " + "; ".join(errs)
                               + (" | Warnings: " + "; ".join(warns) if warns else ""))
        current = self.page(app_id, page["id"], fresh=True)  # checks it exists in that app
        summary = {
            "blocks_before": len(current.get("blocks", [])),
            "blocks_after": len(page.get("blocks", [])),
            "actions_before": len(current.get("actions", []) or []),
            "actions_after": len(page.get("actions", []) or []),
            "warnings": warns,
            "diff": page_diff(current, page),
        }
        if dry_run:
            return {"dry_run": True, **summary}
        bk = self.backup(app_id, f"before-save-page-{page['id']}")
        self.request("POST", "/page/", app_id=app_id, json_body=page)
        self._invalidate(app_id)
        return {"saved": True, "page_id": page["id"], "backup": str(bk), **summary}

    # -- block-level editing (read the current page, modify, save with backup)
    def add_block(self, app_id: int, page_id: int, block: dict, dry_run: bool = False) -> dict:
        """Add a block. Without an id, max(id)+1 is assigned. Returns the assigned id."""
        page = self.page(app_id, page_id, fresh=True)
        blocks = page.setdefault("blocks", [])
        block = dict(block)
        if block.get("id") is None:
            block["id"] = max([b.get("id", 0) for b in blocks if isinstance(b.get("id"), int)] + [0]) + 1
        if page.get("newLayoutSystem"):
            block.setdefault("layoutParent", None)
            block.setdefault("columnSpan", 4)
            block.setdefault("rowSpan", 1)
        blocks.append(block)
        return {"block_id": block["id"], **self.save_page(app_id, page, dry_run=dry_run)}

    def update_block(self, app_id: int, page_id: int, block_id: int, changes: dict,
                     dry_run: bool = False) -> dict:
        """Change block properties (shallow merge; a None value removes the property)."""
        page = self.page(app_id, page_id, fresh=True)
        for b in page.get("blocks", []):
            if b.get("id") == block_id:
                for k, v in changes.items():
                    if k in ("id",):
                        continue
                    if v is None:
                        b.pop(k, None)
                    else:
                        b[k] = v
                return self.save_page(app_id, page, dry_run=dry_run)
        raise FrontlyError(f"Block {block_id} does not exist on page {page_id}")

    def remove_block(self, app_id: int, page_id: int, block_id: int, dry_run: bool = False) -> dict:
        """Remove a block and, if it is a Row/Column, its children too (layoutParent/parent)."""
        page = self.page(app_id, page_id, fresh=True)
        blocks = page.get("blocks", [])
        if block_id not in {b.get("id") for b in blocks}:
            raise FrontlyError(f"Block {block_id} does not exist on page {page_id}")
        drop = {block_id}
        changed = True
        while changed:
            changed = False
            for b in blocks:
                if b.get("id") not in drop and (b.get("layoutParent") in drop or b.get("parent") in drop):
                    drop.add(b["id"])
                    changed = True
        page["blocks"] = [b for b in blocks if b.get("id") not in drop]
        return {"removed": sorted(drop), **self.save_page(app_id, page, dry_run=dry_run)}

    def create_page(self, app_id: int, name: str, route: str) -> dict:
        p = self.request("POST", "/create_page/", app_id=app_id, json_body={"name": name, "route": route})
        self._invalidate(app_id)
        if isinstance(p, dict) and isinstance(p.get("id"), int):
            self.created_pages.add(p["id"])
        return p

    def duplicate_page(self, app_id: int, page_id: int) -> dict:
        p = self.request("POST", "/duplicate_page/", app_id=app_id, json_body={"id": page_id})
        self._invalidate(app_id)
        if isinstance(p, dict) and isinstance(p.get("id"), int):
            self.created_pages.add(p["id"])
        return p

    def delete_page(self, app_id: int, page_id: int, confirm_name: str | None = None) -> dict:
        """Delete a page (DELETE /page/). The editor flags this as irreversible.

        Only proceeds if this client created the page in the current session, or if confirm_name
        matches its exact name (explicit confirmation from the owner).
        """
        page = self.page(app_id, page_id, fresh=True)
        name = page.get("name") or ""
        if page_id not in self.created_pages and confirm_name != name:
            raise FrontlyError(
                f"Page {page_id} '{name}' was not created in this session. To delete it pass "
                "confirm_name with its exact name (only with the owner's permission)."
            )
        bk = self.backup(app_id, f"before-delete-page-{page_id}")
        self.request("DELETE", "/page/", app_id=app_id, json_body={"id": page_id})
        self._invalidate(app_id)
        self.created_pages.discard(page_id)
        return {"deleted": True, "page_id": page_id, "name": name, "backup": str(bk)}

    def restore_page_version(self, app_id: int, page_id: int, version_id: int) -> dict:
        self.backup(app_id, f"before-restore-page-{page_id}")
        r = self.request("POST", "/page_history/", app_id=app_id,
                         json_body={"version_id": version_id, "page_id": page_id})
        self._invalidate(app_id)
        new = (r or {}).get("new_page") if isinstance(r, dict) else None
        if isinstance(new, dict) and isinstance(new.get("id"), int):
            self.created_pages.add(new["id"])
        return r

    def compose_page(self, app_id: int, page_id: int, layout: list, theme: str | dict | None = None,
                     page_props: dict | None = None, dry_run: bool = False) -> dict:
        """Replace a page's blocks and actions with a composed layout (see frontly.compose), optionally
        set page props (name, icon, requireLogin...) and apply a theme. The page must exist."""
        from .compose import compose

        page = self.page(app_id, page_id, fresh=True)
        blocks, actions = compose(layout, self.config(app_id))
        page.update(page_props or {})
        page.update({"newLayoutSystem": True, "blocks": blocks, "actions": actions})
        if theme is not None:
            from .themes import theme_page
            page, _ = theme_page(page, theme)
        return self.save_page(app_id, page, dry_run=dry_run)

    def page_url(self, app_id: int, page_id: int) -> str:
        cfg = self.config(app_id)
        sub = (cfg.get("app") or {}).get("subdomain") or cfg.get("subdomain")
        return f"https://{sub}.frontly.ai/{self.page(app_id, page_id).get('route')}"

    # -- local backups and in-place rollback
    def list_backups(self, app_id: int, page_id: int | None = None, limit: int = 20) -> list[dict]:
        """Local backups of an app (newest first). With page_id, only backups that contain that page."""
        d = BACKUP_DIR / str(app_id)
        out: list[dict] = []
        for f in sorted(d.glob("*.json"), reverse=True) if d.is_dir() else []:
            item: dict[str, Any] = {"file": str(f), "name": f.name}
            if page_id is not None:
                try:
                    cfg = json.loads(f.read_text(encoding="utf-8"))
                except ValueError:
                    continue
                pg = next((p for p in cfg.get("pages", []) if p.get("id") == page_id), None)
                if pg is None:
                    continue
                item.update({"page_name": pg.get("name"), "blocks": len(pg.get("blocks", []) or []),
                             "deleted": bool(pg.get("deleted_at"))})
            out.append(item)
            if len(out) >= limit:
                break
        return out

    def _page_from_backup(self, app_id: int, page_id: int, backup: str) -> dict:
        f = Path(backup)
        if not f.is_absolute() and not f.exists():
            f = BACKUP_DIR / str(app_id) / backup
        cfg = json.loads(f.read_text(encoding="utf-8"))
        pg = next((p for p in cfg.get("pages", []) if p.get("id") == page_id), None)
        if pg is None:
            raise FrontlyError(f"Page {page_id} is not in backup {f.name}")
        return pg

    def rollback_page(self, app_id: int, page_id: int, backup: str, dry_run: bool = False) -> dict:
        """Put back a page as it was in a local backup, IN PLACE (same id). page_history restore
        creates a new page instead."""
        pg = self._page_from_backup(app_id, page_id, backup)
        pg = {k: v for k, v in pg.items() if k != "deleted_at"}
        return self.save_page(app_id, pg, dry_run=dry_run)

    def recreate_page(self, app_id: int, page_id: int, backup: str, route: str | None = None,
                      name: str | None = None) -> dict:
        """Recreate a deleted page from a local backup as a NEW page (new id), copying blocks,
        actions and page settings. DELETE /page/ is a hard delete, so this is the only way back."""
        old = self._page_from_backup(app_id, page_id, backup)
        new = self.create_page(app_id, name or old.get("name"), route or old.get("route"))
        page = {**{k: v for k, v in old.items() if k not in ("id", "deleted_at", "app", "route", "name")},
                "id": new["id"], "name": new.get("name"), "route": new.get("route")}
        return {"new_page_id": new["id"], **self.save_page(app_id, page)}

    def apply_theme(self, app_id: int, page_id: int, theme: str | dict, apply_app_styling: bool = False,
                    overwrite: bool = False, dry_run: bool = False) -> dict:
        """EXPERIMENTAL: apply a theme (themes/<name>.json) to one page; optionally to app styling too."""
        from .themes import load_theme, theme_page

        t = load_theme(theme)
        page, summary = theme_page(self.page(app_id, page_id, fresh=True), t, overwrite=overwrite)
        result = {"page": self.save_page(app_id, page, dry_run=dry_run), **summary}
        if apply_app_styling and (t.get("app_styling") or t.get("primary_color")):
            cur = self.config(app_id, fresh=True).get("app", {})
            changes: dict[str, Any] = {}
            if t.get("app_styling"):
                changes["styling"] = {**(cur.get("styling") or {}), **t["app_styling"]}
            if t.get("primary_color"):
                changes["primary_color"] = t["primary_color"]
            result["app_settings"] = {"dry_run": True, "changes": changes} if dry_run \
                else {"saved": True, "result": self.update_app_settings(app_id, changes)}
        return result

    def update_app_settings(self, app_id: int, changes: dict) -> Any:
        """Partial update: the editor sends only the changed fields to /app_settings/ (verified)."""
        self.backup(app_id, "before-app-settings")
        r = self.request("POST", "/app_settings/", app_id=app_id, json_body=changes)
        self._invalidate(app_id)
        return r

    def set_navigation(self, app_id: int, order: list | None = None, hidden: list | None = None,
                       nav_type: str | None = None, dry_run: bool = False) -> dict:
        """Page order and hidden pages of the navigation bar (verified 2026-12-12 on the demo app).

        The live app reads ``app.navigation.pageOrder = [{value: page_id, label, hidePage, section}]``; the editor
        panel shows it under the name ``pageOptions``, which the live app ignores. ``order`` and ``hidden`` take page
        ids, routes or names; pages not in ``order`` keep their place after the listed ones. ``nav_type`` is
        ``header`` or ``sidebar``. The rest of ``navigation`` (colors, logo, sections) is kept.
        """
        cfg = self.config(app_id, fresh=True)
        pages = [p for p in cfg.get("pages", []) if not p.get("deleted_at")]

        def pid(ref: Any) -> int:
            for p in pages:
                if ref in (p.get("id"), p.get("route"), p.get("name"), str(p.get("id"))):
                    return p["id"]
            raise FrontlyError(f"set_navigation: no page {ref!r} in app {app_id}")

        nav = dict((cfg.get("app") or {}).get("navigation") or {})
        old = {o.get("value"): o for o in nav.get("pageOrder") or [] if isinstance(o, dict)}
        ids = [pid(r) for r in (order or [])]
        ids += [o for o in old if o not in ids and any(p["id"] == o for p in pages)]
        ids += [p["id"] for p in pages if p["id"] not in ids]
        hide = {pid(r) for r in (hidden or [])} if hidden is not None else None
        names = {p["id"]: p.get("name") for p in pages}
        nav["pageOrder"] = [{**old.get(i, {}), "value": i, "label": names[i],
                             "hidePage": (i in hide) if hide is not None else bool(old.get(i, {}).get("hidePage"))}
                            for i in ids]
        nav.pop("pageOptions", None)
        if nav_type:
            if nav_type not in ("header", "sidebar"):
                raise FrontlyError("nav_type must be 'header' or 'sidebar'")
            nav["type"] = nav_type
        if dry_run:
            return {"dry_run": True, "navigation": nav}
        return {"saved": True, "result": self.update_app_settings(app_id, {"navigation": nav}), "navigation": nav}

    def create_app(self, name: str, subdomain: str, ai_prompt: str | None = None,
                   copy_data_integrations: bool = False, from_app_id: int | None = None) -> Any:
        """Create an app. With ai_prompt it uses Frontly's own AI generator (10-8000 chars).

        Google Sheets access is stored per app: a new app can only read sheets if it is created with
        copy_data_integrations=True *from* an app that has Google connected (from_app_id), otherwise
        /sheet_management/ answers "No valid Google Sheets credentials" (verified 2026-12-12)."""
        body: dict[str, Any] = {"name": name, "subdomain": subdomain,
                                "copy_data_integrations": copy_data_integrations}
        if ai_prompt:
            body["ai_prompt"] = ai_prompt
        return self.request("POST", "/create_app/", app_id=from_app_id, json_body=body,
                            timeout=120 if ai_prompt else 30)

    # -- Google Sheets data sources (verified 2026-12-12)
    def sheet_tabs(self, app_id: int, spreadsheet_id: str) -> list[dict]:
        """Tabs of a Google Sheet as Frontly sees them (read-only step of "Add Google Sheet")."""
        r = self.request("POST", "/sheet_management/", app_id=app_id, read_like=True,
                         json_body={"title": None, "spreadsheet_id": spreadsheet_id})
        if isinstance(r, dict) and r.get("error"):
            raise FrontlyError(f"sheet_management: {r['error']}")
        return (r or {}).get("tabs", []) if isinstance(r, dict) else []

    def connect_google_sheet(self, app_id: int, spreadsheet_id: str, tab_names: list[str] | None = None,
                             dry_run: bool = False) -> dict:
        """Import tabs of a Google Sheet as data sources. NOTE: Frontly inserts a `frontly_id` column A into
        every imported tab, shifting existing cells one column right (formulas follow automatically)."""
        tabs = self.sheet_tabs(app_id, spreadsheet_id)
        existing = {(str(s.get("spreadsheet_id")), str(s.get("tab_id")))
                    for s in self.config(app_id, fresh=True).get("spreadsheets", [])}
        chosen = [dict(t, label=t.get("tab_name"), value=True) for t in tabs
                  if (tab_names is None or t.get("tab_name") in tab_names)
                  and (str(t.get("spreadsheet_id")), str(t.get("tab_id"))) not in existing]
        summary = {"available": [t.get("tab_name") for t in tabs], "importing": [t["label"] for t in chosen]}
        if dry_run or not chosen:
            return {**summary, "dry_run": dry_run}
        self.backup(app_id, "before-import-tabs")
        r = self.request("POST", "/import_tabs/", app_id=app_id, json_body={"tabs": chosen})
        self._invalidate(app_id)
        return {**summary, "data_sources": [{"id": s.get("id"), "tab": s.get("tab_name"), "headers": s.get("headers")}
                                            for s in (r or {}).get("spreadsheets", [])]}

    def set_column_types(self, app_id: int, data_source_id: int, columns: dict, dry_run: bool = False) -> dict:
        """Set column settings of a data source (the editor's "Edit Fields"): {column: {"type": "integer" |
        "float" | "date" | "text" | "boolean", "componentId": "Input" | "Select" | "Switch" | "DateTimePicker",
        "options": [{"label", "value"}]}}. Saves the full data source object, as the editor does."""
        ds = next((x for x in self.config(app_id, fresh=True).get("spreadsheets", [])
                   if x.get("id") == data_source_id), None)
        if ds is None:
            raise FrontlyError(f"{data_source_id} is not a data source of app {app_id}")
        unknown = [c for c in columns if c not in (ds.get("headers") or [])]
        if unknown:
            raise FrontlyError(f"not columns of '{ds.get('title')}': {unknown}")
        fd = copy.deepcopy(ds.get("field_data") or {})
        cfg = fd.setdefault("config", {})
        changes = {}
        for col, settings in columns.items():
            before = cfg.get(col, {})
            after = {**before, **settings}
            if after != before:
                changes[col] = {"from": {k: before.get(k) for k in settings}, "to": settings}
                cfg[col] = after
        if dry_run or not changes:
            return {"dry_run": dry_run, "changes": changes}
        self.backup(app_id, "before-column-types")
        obj = dict(ds)  # the editor posts the whole object
        obj["field_data"] = fd
        self.request("POST", "/sheet_management/", app_id=app_id, json_body=obj)
        self._invalidate(app_id)
        return {"changes": changes}

    DS_OPTIONS = {"allow_public_access", "title"}

    def set_data_source_options(self, app_id: int, data_source_id: int, options: dict,
                                dry_run: bool = False) -> dict:
        """Data source settings other than columns: allow_public_access (signed-out visitors can read it: needed
        by tables, stats and charts on public pages) and title. Saves the full object, as the editor does."""
        bad = set(options) - self.DS_OPTIONS
        if bad:
            raise FrontlyError(f"unsupported data source options {sorted(bad)}; allowed: {sorted(self.DS_OPTIONS)}")
        ds = next((x for x in self.config(app_id, fresh=True).get("spreadsheets", [])
                   if x.get("id") == data_source_id), None)
        if ds is None:
            raise FrontlyError(f"{data_source_id} is not a data source of app {app_id}")
        changes = {k: {"from": ds.get(k), "to": v} for k, v in options.items() if ds.get(k) != v}
        if dry_run or not changes:
            return {"dry_run": dry_run, "changes": changes}
        self.backup(app_id, "before-data-source-options")
        self.request("POST", "/sheet_management/", app_id=app_id, json_body={**ds, **options})
        self._invalidate(app_id)
        return {"changes": changes}

    def quote(self, app_id: int, data_source_id: int, updates: dict, results: list[str]) -> dict:
        """Run a QuoteCalculator-style request: write input cells, read result cells (UPDATE_AND_RETREIVE).
        NOTE: this writes into the sheet, exactly as a visitor's quote does."""
        sub = (self.config(app_id).get("app") or {}).get("subdomain")
        return self.request("POST", "/google_sheets/", app_id=app_id, json_body={
            "spreadsheet_id": data_source_id, "method": "UPDATE_AND_RETREIVE",
            "domain": f"{sub}.frontly.ai", "updates": updates, "results": results})

    # -- rows of a data source (the editor's /google_sheets/ calls; also Frontly DB and other services)
    def _rows_call(self, app_id: int, data_source_id: int, method: str, read_like: bool = False, **extra) -> Any:
        sub = (self.config(app_id).get("app") or {}).get("subdomain")
        ds = next((s for s in self.config(app_id).get("spreadsheets", []) if s.get("id") == data_source_id), None)
        if ds is None:
            raise FrontlyError(f"{data_source_id} is not a data source of app {app_id}")
        body = {"spreadsheet_id": data_source_id, "method": method, "domain": f"{sub}.frontly.ai", **extra}
        if method == "GET_ALL" and ds.get("service"):
            body.setdefault("service", ds["service"])
        return self.request("POST", "/google_sheets/", app_id=app_id, json_body=body, read_like=read_like)

    @staticmethod
    def _kv(values: dict) -> list[dict]:
        """Row writes take a list of {key, value} (as the editor's GOOGLE step sends them), not a dict."""
        return [{"key": k, "value": v} for k, v in values.items()]

    def list_rows(self, app_id: int, data_source_id: int, filters: list | None = None,
                  page: int = 1, per_page: int = 50) -> dict:
        """Rows of a data source, live (not the cached copy in the config)."""
        r = self._rows_call(app_id, data_source_id, "GET_ALL", read_like=True, filters=filters or [],
                            pagination={"page": page, "per_page": per_page}, refresh_object=None,
                            filters_condition_type="all") or {}
        rows = r.get("data") if isinstance(r, dict) else r
        if isinstance(rows, dict):  # some services nest one level deeper
            r, rows = rows, rows.get("data", [])
        rows = [{k: v for k, v in x.items() if k != "frontly_data"} for x in (rows or [])]
        return {"rows": rows, "headers": (r or {}).get("headers", []) if isinstance(r, dict) else [],
                "pagination": (r or {}).get("pagination") or {} if isinstance(r, dict) else {}}

    def get_row(self, app_id: int, data_source_id: int, row_id: Any, row_id_column: str = "frontly_id") -> dict:
        r = self._rows_call(app_id, data_source_id, "GET_ROW", read_like=True, row_id=row_id,
                            row_id_column=row_id_column) or {}
        d = r.get("data", r) if isinstance(r, dict) else {}
        return d.get("data", d) if isinstance(d, dict) and isinstance(d.get("data"), dict) else d

    def check_row_values(self, app_id: int, data_source_id: int, values: dict) -> dict:
        """Check values against the data source's columns and types (field_data) before writing them.

        Returns {"values": normalized, "errors": [...], "warnings": [...]}. Dates are rewritten in the app's
        date format (app.date_format.inputDate, Frontly default YYYY/MM/DD); booleans become TRUE/FALSE;
        numbers must use a dot for decimals; Select columns must use one of their options."""
        from .rowtypes import check_values

        cfg = self.config(app_id)
        ds = next((x for x in cfg.get("spreadsheets", []) if x.get("id") == data_source_id), None)
        if ds is None:
            raise FrontlyError(f"{data_source_id} is not a data source of app {app_id}")
        fmt = ((cfg.get("app") or {}).get("date_format") or {}).get("inputDate") or "YYYY/MM/DD"
        return check_values(ds, values, fmt)

    def create_row(self, app_id: int, data_source_id: int, values: dict, dry_run: bool = False) -> Any:
        chk = self.check_row_values(app_id, data_source_id, values)
        if dry_run or chk["errors"]:
            return {"dry_run": dry_run, "would_create": chk["values"], "errors": chk["errors"],
                    "warnings": chk["warnings"], **({"refused": True} if chk["errors"] else {})}
        r = self._rows_call(app_id, data_source_id, "CREATE_ROW", values=self._kv(chk["values"]))
        return {"row": r, "warnings": chk["warnings"]}

    def update_row(self, app_id: int, data_source_id: int, row_id: Any, values: dict,
                   row_id_column: str = "frontly_id", dry_run: bool = False) -> Any:
        chk = self.check_row_values(app_id, data_source_id, values)
        values = chk["values"]
        before = self.get_row(app_id, data_source_id, row_id, row_id_column)
        changes = {k: {"from": before.get(k), "to": v} for k, v in values.items() if str(before.get(k)) != str(v)}
        if dry_run or chk["errors"]:
            return {"dry_run": dry_run, "row": before, "changes": changes, "errors": chk["errors"],
                    "warnings": chk["warnings"], **({"refused": True} if chk["errors"] else {})}
        r = self._rows_call(app_id, data_source_id, "UPDATE_ROW", row_id=row_id, row_id_column=row_id_column,
                            values=self._kv(values))
        return {"changes": changes, "result": r}

    def delete_row(self, app_id: int, data_source_id: int, row_id: Any, row_id_column: str = "frontly_id",
                   dry_run: bool = False) -> Any:
        before = self.get_row(app_id, data_source_id, row_id, row_id_column)
        if dry_run:
            return {"dry_run": True, "would_delete": before}
        self._rows_call(app_id, data_source_id, "DELETE_ROW", row_id=row_id, row_id_column=row_id_column)
        return {"deleted": before}

    # ------------------------------------------------------------- utilities
    def block_examples(self, app_ids: list[int], component_id: str, limit: int = 5) -> list[dict]:
        """Real examples of a block type taken from your apps."""
        out: list[dict] = []
        for aid in app_ids:
            try:
                pages = self.config(aid).get("pages", [])
            except FrontlyError:
                continue
            for p in pages:
                for b in p.get("blocks", []):
                    if b.get("componentId") == component_id:
                        out.append({"app_id": aid, "page": p.get("name"), "block": b})
                        if len(out) >= limit:
                            return out
        return out
