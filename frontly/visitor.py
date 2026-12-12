"""Visitor test of a live Frontly page (optional: needs Playwright).

Opens https://<subdomain>.frontly.ai/<route> on desktop and phone viewports, signed out (as a public visitor) or
signed in (the editor's "View live page" link), optionally fills fields by their visible label and presses a
button, then reports what a person would notice: JavaScript errors, failed requests, "required" messages,
the page text after submitting, and one screenshot per viewport. The token is never printed or returned.
"""
from __future__ import annotations

import os
import re
from pathlib import Path

VIEWPORTS = {
    "desktop": {"viewport": {"width": 1440, "height": 1000}},
    "phone": {"viewport": {"width": 390, "height": 844}, "device_scale_factor": 2, "is_mobile": True,
              "has_touch": True},
}
REQUIRED_RE = re.compile(r"(this field is required|required field|campo (es )?obligatorio)", re.I)
TRUE_WORDS = {"true", "yes", "on", "1", "sí", "si"}


def _label_xpath(label: str) -> str:
    lit = "concat('" + label.replace("'", "', \"'\", '") + "', '')" if "'" in label else f"'{label}'"
    return f"xpath=(//*[not(self::script) and not(self::style) and normalize-space(text())={lit}])[1]"


def _fill(pg, label: str, value) -> str:
    """Fill the control for a visible label. Frontly renders `label="<label>"` on its inputs and selects; switches
    are styled divs right after the label text. Returns how it was filled, or raises LookupError."""
    esc = label.replace("\\", "\\\\").replace('"', '\\"')
    ctrl = pg.locator(f'[label="{esc}"]')
    if isinstance(value, bool) or (not ctrl.count() and str(value).strip().lower() in TRUE_WORDS | {"false", "no"}):
        want = value if isinstance(value, bool) else str(value).strip().lower() in TRUE_WORDS
        lab = pg.locator(_label_xpath(label))
        if lab.count() == 0:
            raise LookupError(f"label not found: {label}")
        if want:
            lab.locator("xpath=following::*[1]").click()
            pg.wait_for_timeout(500)
        return f"switch {'on' if want else 'left off'}"
    if ctrl.count() == 0:
        raise LookupError(f"no field labelled {label!r}")
    c = ctrl.first
    tag = c.evaluate("e => e.tagName")
    if tag == "SELECT":
        c.select_option(label=str(value))
        return "select"
    # Human pace matters: Frontly forms keep their values in React state, and changes fired faster than a re-render
    # overwrite each other (fields typed earlier come back empty). A person never hits this; a script does.
    target = c if tag in ("INPUT", "TEXTAREA") else (c.locator("input, textarea").first
                                                       if c.locator("input, textarea").count() else None)
    if target is not None:
        target.click()
        pg.wait_for_timeout(300)
        pg.keyboard.press("Control+A")
        pg.keyboard.type(str(value), delay=60)
        pg.wait_for_timeout(500)
        return "typed"
    c.click()  # custom dropdown: open it, then click the option
    pg.wait_for_timeout(600)
    pg.get_by_text(str(value), exact=True).last.click()
    pg.wait_for_timeout(500)
    return "dropdown"


def check_page(subdomain: str, route: str, out_dir: str | Path, signed_in: bool = False,
               viewports: tuple[str, ...] = ("desktop", "phone"), fill: dict | None = None,
               submit: str | None = None, wait: float = 8.0, after_submit_wait: float = 15.0,
               expect: list[str] | None = None, login_link: str | None = None,
               absent: list[str] | None = None) -> dict:
    """expect: texts that must be visible at the end (a result label, an error message for a negative test).
    absent: texts that must NOT be visible (another user's rows, a page link a group must not see).
    login_link: a user's login link (user_login_link): the page is visited signed in as that user. The link is
    never returned or written to the report."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as e:  # pragma: no cover
        raise RuntimeError("Playwright is not installed: pip install -e '.[screenshot]'") from e
    from . import client  # noqa: F401  (loads .env)

    url = f"https://{subdomain}.frontly.ai/{route.strip('/')}"
    if signed_in:
        token = os.environ.get("FRONTLY_TOKEN")
        if not token:
            raise RuntimeError("FRONTLY_TOKEN not set (env or .env)")
        url += f"?magic={token}"
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    report: dict = {"page": f"https://{subdomain}.frontly.ai/{route.strip('/')}",
                    "signed_in": "as an end user" if login_link else signed_in, "viewports": {}}
    with sync_playwright() as p:
        try:
            b = p.chromium.launch()
        except Exception:
            b = p.chromium.launch(channel="chrome")
        try:
            for vp in viewports:
                ctx = b.new_context(**VIEWPORTS[vp])
                pg = ctx.new_page()
                js_errors: list[str] = []
                failed: list[str] = []
                pg.on("pageerror", lambda e: js_errors.append(str(e)[:200]))
                pg.on("response", lambda r: failed.append(f"{r.status} {r.url.split('?')[0]}")
                      if r.status >= 400 else None)
                if login_link and "magic=" in login_link:  # a session token: open the page with it directly
                    pg.goto(url + "?magic=" + login_link.split("magic=", 1)[1].split("&")[0],
                            wait_until="networkidle", timeout=60000)
                    pg.wait_for_timeout(3000)
                    if pg.url.split("?")[0].rstrip("/") != url.rstrip("/"):
                        # signing in sends the user to their group's default page: come back, still signed in
                        js_errors.clear()
                        pg.goto(url, wait_until="networkidle", timeout=60000)
                else:
                    if login_link:
                        pg.goto(login_link, wait_until="networkidle", timeout=60000)
                        pg.wait_for_timeout(4000)
                    pg.goto(url, wait_until="networkidle", timeout=60000)
                pg.wait_for_timeout(int(wait * 1000))
                r: dict = {"final_url": pg.url.split("?")[0]}
                if fill:
                    r["filled"], r["not_filled"] = {}, {}
                    for label, value in fill.items():
                        try:
                            r["filled"][label] = _fill(pg, label, value)
                        except Exception as e:  # report and go on: the point is to see what a visitor sees
                            r["not_filled"][label] = str(e).splitlines()[0][:120]
                if submit:
                    try:
                        pg.get_by_text(submit, exact=True).last.click()
                        pg.wait_for_timeout(int(after_submit_wait * 1000))
                        r["submitted"] = True
                    except Exception as e:
                        r["submitted"] = False
                        r["submit_error"] = str(e).splitlines()[0][:120]
                text = pg.inner_text("body")
                r["required_messages"] = len(REQUIRED_RE.findall(text))
                r["text"] = re.sub(r"\n{2,}", "\n", text)[:3000]
                r["missing_expected"] = [e for e in (expect or []) if e not in text]
                r["unexpected_present"] = [e for e in (absent or []) if e in text]
                r["js_errors"] = js_errors[:5]
                r["failed_requests"] = [f for f in failed if "magic=" not in f
                                        and not (login_link and f.endswith(login_link.split("?")[0]))][:10]
                shot = out_dir / f"{route.strip('/').replace('/', '_') or 'home'}-{vp}.png"
                pg.screenshot(path=str(shot), full_page=True)
                r["screenshot"] = str(shot)
                report["viewports"][vp] = r
                ctx.close()
        finally:
            b.close()
    report["ok"] = all(not v["js_errors"] and not v.get("not_filled") and v.get("submitted", True)
                       and not v["missing_expected"] and not v["unexpected_present"]
                       and (not submit or expect or v["required_messages"] == 0)
                       for v in report["viewports"].values())
    return report
