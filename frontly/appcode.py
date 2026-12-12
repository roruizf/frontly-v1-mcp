"""Apps as code: keep a Frontly app's pages as JSON files, compare them with the live app, push changes back.

Layout written by pull():

    <dir>/<subdomain>/app.json            app settings (secrets removed)
    <dir>/<subdomain>/data_sources.json   data sources: id, title, tab, service, headers, column settings (no rows)
    <dir>/<subdomain>/pages/<route>.json  one file per page (blocks, actions, settings), stable key order

push() only sends pages, through save_page (shorthand expansion, validation, backup). App settings and data
sources are read-only here: their diff is reported so a person can decide.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from .shorthand import page_diff

SECRET_KEY = re.compile(r"(api_?key|_key$|token|secret|password|webhook|stripe|smtp|private)", re.I)
DS_KEEP = ("id", "title", "tab_name", "tab_id", "spreadsheet_id", "service", "headers", "field_data",
           "hidden_filters", "allow_public_access")


def _scrub(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {k: ("<removed>" if SECRET_KEY.search(k) and v not in (None, "", False, [], {}) else _scrub(v))
                for k, v in obj.items()}
    if isinstance(obj, list):
        return [_scrub(x) for x in obj]
    return obj


def _dump(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")


def _page_file(page: dict) -> str:
    route = (page.get("route") or "").strip("/") or f"page-{page.get('id')}"
    return re.sub(r"[^A-Za-z0-9._-]+", "_", route) + ".json"


def app_dir(config: dict, base: str | Path) -> Path:
    app = config.get("app") or {}
    return Path(base) / (app.get("subdomain") or str(app.get("id")))


def pull(client, app_id: int, base: str | Path = "apps") -> dict:
    cfg = client.config(app_id, fresh=True)
    root = app_dir(cfg, base)
    _dump(root / "app.json", _scrub(cfg.get("app") or {}))
    _dump(root / "data_sources.json",
          [{k: s.get(k) for k in DS_KEEP} for s in cfg.get("spreadsheets", []) if not s.get("deleted")])
    pages_dir = root / "pages"
    live = [p for p in cfg.get("pages", []) if not p.get("deleted_at")]
    written = set()
    for p in live:
        name = _page_file(p)
        _dump(pages_dir / name, p)
        written.add(name)
    stale = sorted(f.name for f in pages_dir.glob("*.json") if f.name not in written) if pages_dir.is_dir() else []
    return {"dir": str(root), "pages": len(live), "data_sources": len(cfg.get("spreadsheets", [])),
            "local_only_pages": stale}


def _local_pages(root: Path) -> dict[str, dict]:
    return {f.name: json.loads(f.read_text(encoding="utf-8")) for f in sorted((root / "pages").glob("*.json"))}


def diff(client, app_id: int, base: str | Path = "apps") -> dict:
    """What differs between the local files and the live app (local -> live direction: what push would do)."""
    cfg = client.config(app_id, fresh=True)
    root = app_dir(cfg, base)
    if not (root / "pages").is_dir():
        raise FileNotFoundError(f"{root}/pages not found: run pull first")
    live = {p["id"]: p for p in cfg.get("pages", []) if not p.get("deleted_at")}
    out: dict[str, Any] = {"dir": str(root), "changed": {}, "unchanged": 0, "new_local": [], "missing_locally": []}
    seen = set()
    for name, page in _local_pages(root).items():
        pid = page.get("id")
        if pid not in live:
            out["new_local"].append(name)
            continue
        seen.add(pid)
        d = page_diff(live[pid], page)
        if any(d.values()):
            out["changed"][name] = {"id": pid, **{k: v for k, v in d.items() if v}}
        else:
            out["unchanged"] += 1
    out["missing_locally"] = sorted(_page_file(p) for pid, p in live.items() if pid not in seen)
    local_app = json.loads((root / "app.json").read_text(encoding="utf-8")) if (root / "app.json").exists() else {}
    live_app = _scrub(cfg.get("app") or {})
    out["app_settings_changed"] = sorted(k for k in set(local_app) | set(live_app)
                                         if local_app.get(k) != live_app.get(k))
    return out


def push(client, app_id: int, base: str | Path = "apps", pages: list[str] | None = None,
         dry_run: bool = True) -> dict:
    """Save changed pages (all, or only the file names/routes in `pages`) through save_page."""
    d = diff(client, app_id, base)
    root = Path(d["dir"])
    local = _local_pages(root)
    wanted = {p if p.endswith(".json") else _page_file({"route": p}) for p in (pages or [])}
    results = {}
    for name, info in d["changed"].items():
        if wanted and name not in wanted:
            continue
        results[name] = client.save_page(app_id, local[name], dry_run=dry_run)
    return {"dry_run": dry_run, "pushed" if not dry_run else "would_push": list(results),
            "results": results, "skipped_new_local": d["new_local"],
            "app_settings_changed_not_pushed": d["app_settings_changed"]}
