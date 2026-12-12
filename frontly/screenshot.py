"""Live screenshots of Frontly pages, as the editor user (optional: needs Playwright).

Uses the editor's own "View Live Page" link: https://<subdomain>.frontly.ai/<route>?magic=<token>.
The token comes from FRONTLY_TOKEN (env or .env) and is never printed or returned.
Install: pip install -e '.[screenshot]'  (uses the bundled Chromium, or the installed Chrome as fallback).
"""
from __future__ import annotations

import os
from pathlib import Path


def take(subdomain: str, route: str, out: str | Path, width: int = 1440, height: int = 1000,
         wait: float = 20.0, full_page: bool = True, token: str | None = None) -> dict:
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as e:  # pragma: no cover
        raise RuntimeError("Playwright is not installed: pip install -e '.[screenshot]' "
                           "&& playwright install chromium (or have Google Chrome installed)") from e
    from . import client  # noqa: F401  (loads .env)

    token = token or os.environ.get("FRONTLY_TOKEN")
    if not token:
        raise RuntimeError("FRONTLY_TOKEN not set (env or .env)")
    url = f"https://{subdomain}.frontly.ai/{route.strip('/')}?magic={token}"
    errors: list[str] = []
    with sync_playwright() as p:
        try:
            b = p.chromium.launch()
        except Exception:
            b = p.chromium.launch(channel="chrome")
        try:
            pg = b.new_page(viewport={"width": width, "height": height})
            pg.on("pageerror", lambda e: errors.append(str(e)[:200]))
            pg.goto(url, wait_until="networkidle", timeout=60000)
            pg.wait_for_timeout(int(wait * 1000))
            pg.screenshot(path=str(out), full_page=full_page)
            final = pg.url.split("?")[0]
        finally:
            b.close()
    return {"file": str(out), "url": final, "js_errors": errors[:5]}
