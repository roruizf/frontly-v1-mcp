"""MCP server to build apps in Frontly V1 with an agent.

Run:  python -m frontly.server   (stdio transport)
Env: FRONTLY_TOKEN (required, or in .env), FRONTLY_APP_ID (default app, optional)
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP, Image

from .client import Frontly, FrontlyError

DOCS = Path(__file__).resolve().parent.parent / "docs"
mcp = FastMCP(
    "frontly-v1",
    instructions=(
        "Tools to read and build apps in Frontly V1 (app.frontly.ai, classic editor; NOT V2). "
        "Before designing a page read frontly_guide, use block_reference for each block type and look at existing pages with get_page. "
        "Flow: get_app -> list_data_sources -> create_page -> save_page(dry_run=True) -> save_page. "
        "save_page replaces the WHOLE page; always start from the current JSON (or use add_block/update_block). "
        "Use newLayoutSystem=true on new pages. Every write leaves a local backup. "
        "Writes may be limited by FRONTLY_ALLOWED_APPS / FRONTLY_READONLY: a refusal is deliberate, do not work "
        "around it. Before calling a page done: check_page (desktop + phone, signed out for public pages); after "
        "test submissions remove test rows with delete_row. Respect column types (set_column_types) and field "
        "rules (required, isEmail, isNumber, customRegex, min/maxOffset) on forms and calculators."
    ),
)
_client: Frontly | None = None


def fc() -> Frontly:
    global _client
    if _client is None:
        _client = Frontly()
    return _client


def _app(app_id: int | None) -> int:
    aid = app_id or os.environ.get("FRONTLY_APP_ID")
    if not aid:
        raise FrontlyError("Pass app_id or set FRONTLY_APP_ID")
    return int(aid)


@mcp.tool()
def frontly_guide() -> str:
    """Guide to the Frontly page/block format (read before building)."""
    return (DOCS / "BLOCKS.md").read_text(encoding="utf-8")


def block_reference_text(name: str | None = None) -> str:
    """Doc of a block (Table, Stat...) or an action step (NAVIGATE...); without a name, the index."""
    base = DOCS / "blocks"
    if not name:
        return (base / "README.md").read_text(encoding="utf-8")
    for f in [base / f"{name}.md", base / "actions" / f"{name.upper()}.md"]:
        if f.is_file():
            return f.read_text(encoding="utf-8")
    known = sorted(p.stem for p in base.glob("*.md") if p.stem != "README")
    known += sorted(p.stem for p in (base / "actions").glob("*.md"))
    raise FrontlyError(f"'{name}' is not in the catalog. Available: {', '.join(known)}")


@mcp.tool()
def block_reference(component_id: str | None = None) -> str:
    """Valid properties (with defaults, options and conditions) and real examples of a block
    (componentId: Table, Form, Stat, Chart, Row...) or of an action step (NAVIGATE, MODAL, GOOGLE...).
    Without an argument returns the catalog index. Use it before configuring a block."""
    return block_reference_text(component_id)


@mcp.tool()
def list_apps(app_id: int | None = None) -> list[dict]:
    """List all apps in the account."""
    return fc().list_apps(_app(app_id))


@mcp.tool()
def get_app(app_id: int | None = None) -> dict:
    """App summary: pages, data sources, styling and navigation."""
    aid = _app(app_id)
    cfg = fc().config(aid)
    a = cfg.get("app", {})
    return {
        "app": {k: a.get(k) for k in ("id", "name", "subdomain", "primary_color", "logo_font",
                                      "styling", "navigation", "default_page", "user_groups")},
        "pages": [{"id": p["id"], "name": p.get("name"), "route": p.get("route"),
                   "blocks": len(p.get("blocks", [])), "published": p.get("published"),
                   "newLayoutSystem": p.get("newLayoutSystem", False)}
                  for p in cfg.get("pages", []) if not p.get("deleted_at")],
        "data_sources": [{"id": s["id"], "title": s.get("title"), "service": s.get("service"),
                          "headers": s.get("headers")}
                         for s in cfg.get("spreadsheets", []) if not s.get("deleted")],
    }


@mcp.tool()
def get_page(page_id: int, app_id: int | None = None) -> dict:
    """Full JSON of a page (blocks + actions)."""
    return fc().page(_app(app_id), page_id)


@mcp.tool()
def list_data_sources(app_id: int | None = None, sample_rows: int = 3) -> list[dict]:
    """Data sources (Google Sheets, Frontly DB, Supabase...) with columns, types and sample rows."""
    return fc().data_sources(_app(app_id), sample_rows=sample_rows)


@mcp.tool()
def create_page(name: str, route: str, app_id: int | None = None) -> dict:
    """Create an empty page and return its JSON (with id)."""
    return fc().create_page(_app(app_id), name, route)


@mcp.tool()
def save_page(page: dict, app_id: int | None = None, dry_run: bool = True) -> dict:
    """Save the WHOLE page. dry_run=True by default (validate only; returns warnings and a block diff).
    Call again with dry_run=False to write. Backs up before saving.
    Shorthands on blocks (expanded before saving): `columns` (Table: listed columns only, every other column
    incl. relation columns hidden), `fields` (Form/InfoList), `filters` ({"field": "value"} -> hiddenFilters),
    `show_if` (display conditions, also on pages and fields/columns items), `permissions` ({"create"|"edit"|
    "delete": bool or conditions}), `run_if` on action steps. Conditions: "{{ user.Team }} == Design",
    ["{{ params.id }}", "exists"], a list (AND) or {"any": [...]} (OR)."""
    return fc().save_page(_app(app_id), page, dry_run=dry_run)


@mcp.tool()
def validate_page(page: dict, app_id: int | None = None) -> dict:
    """Validate a full page JSON against the editor catalog and the app's data sources/actions.
    Returns {errors, warnings}. Errors block save_page; warnings do not."""
    errs, warns = fc().validate_page(page, _app(app_id))
    return {"errors": errs, "warnings": warns}


@mcp.tool()
def add_block(page_id: int, block: dict, app_id: int | None = None, dry_run: bool = True) -> dict:
    """Add one block to a page (reads the current page, appends, validates, saves with backup).
    Without block.id the next free id is assigned. New-layout pages get columnSpan=4, rowSpan=1,
    layoutParent=null by default. dry_run=True by default."""
    return fc().add_block(_app(app_id), page_id, block, dry_run=dry_run)


@mcp.tool()
def update_block(page_id: int, block_id: int, changes: dict, app_id: int | None = None,
                 dry_run: bool = True) -> dict:
    """Change properties of one block (shallow merge; a null value removes the property).
    dry_run=True by default."""
    return fc().update_block(_app(app_id), page_id, block_id, changes, dry_run=dry_run)


@mcp.tool()
def remove_block(page_id: int, block_id: int, app_id: int | None = None, dry_run: bool = True) -> dict:
    """Remove one block (and its children if it is a Row/Column). dry_run=True by default."""
    return fc().remove_block(_app(app_id), page_id, block_id, dry_run=dry_run)


@mcp.tool()
def delete_page(page_id: int, app_id: int | None = None, confirm_name: str | None = None) -> dict:
    """Delete a page (irreversible in the editor). Only allowed for pages created in this session,
    or when confirm_name equals the page's exact name AND the owner explicitly approved it."""
    return fc().delete_page(_app(app_id), page_id, confirm_name=confirm_name)


@mcp.tool()
def list_themes() -> list[dict]:
    """Available visual themes (themes/*.json) for apply_theme."""
    from .themes import list_themes as _lt
    return _lt()


@mcp.tool()
def apply_theme(page_id: int, theme: str, app_id: int | None = None, apply_app_styling: bool = False,
                overwrite: bool = False, dry_run: bool = True) -> dict:
    """EXPERIMENTAL: style one page with a theme: page padding/background, a one-line <style> RichText
    block (fonts, headings) and per-block customCss (cards, labels, buttons). apply_app_styling=True also
    changes app-wide styling + primary color (affects every page). overwrite=True replaces custom CSS
    the blocks already had. dry_run=True by default."""
    return fc().apply_theme(_app(app_id), page_id, theme, apply_app_styling=apply_app_styling,
                            overwrite=overwrite, dry_run=dry_run)


@mcp.tool()
def compose_page(page_id: int, layout: list, app_id: int | None = None, theme: str | None = None,
                 page_props: dict | None = None, dry_run: bool = True) -> dict:
    """Fastest way to build a page: replace its blocks/actions with a compact layout. Ids, Rows/Columns,
    layoutParent and actions are generated. Layout items, top to bottom:
      block dict (no id) | {"row": [items], ...props} | {"column": [items], ...props}
    Children of a row share the width. Block shorthands: columns / fields / filters / show_if / permissions
    (see save_page). List blocks on public pages: set permissions={"edit": False, "delete": False} or visitors can
    edit and delete records in the default detail view. Action shorthands (each step may add run_if):
      onClick / onRecordClick / onSubmit = step or list of steps, e.g. {"navigate": "<route>"},
      {"url": "https://..."}, {"notify": "Saved"}, {"refresh": [3]}, {"modal": "<custom block>"}, or a full step
      with "type". {"custom_block": "<name>"} places a reusable/repeating custom block.
    Example: [{"componentId":"RichText","content":"<h1>Projects</h1>"},
              {"row":[{"componentId":"Stat","label":"Total","spreadsheet":1,"metric":"Count","size":"extraSmall"},
                      {"componentId":"Button","text":"New","onClick":{"navigate":"new-project"}}]},
              {"componentId":"Table","spreadsheet":1,"columns":["name","status"],"onRecordClick":"default"}]
    theme: optional theme name to apply. dry_run=True by default (returns warnings + diff)."""
    return fc().compose_page(_app(app_id), page_id, layout, theme=theme, page_props=page_props,
                             dry_run=dry_run)


@mcp.tool()
def list_backups(page_id: int | None = None, app_id: int | None = None, limit: int = 20) -> list[dict]:
    """Local backups (newest first). With page_id, only backups containing that page (blocks count, name)."""
    return fc().list_backups(_app(app_id), page_id, limit)


@mcp.tool()
def rollback_page(page_id: int, backup: str, app_id: int | None = None, dry_run: bool = True) -> dict:
    """Put a page back IN PLACE (same id) as it was in a local backup (file name from list_backups).
    Use this to undo a save. dry_run=True by default (shows the diff)."""
    return fc().rollback_page(_app(app_id), page_id, backup, dry_run=dry_run)


@mcp.tool()
def recreate_page(page_id: int, backup: str, app_id: int | None = None, route: str | None = None,
                  name: str | None = None) -> dict:
    """Recreate a DELETED page from a local backup as a new page (new id). DELETE is a hard delete,
    so this is the only way back. Writes immediately."""
    return fc().recreate_page(_app(app_id), page_id, backup, route=route, name=name)


@mcp.tool()
def page_url(page_id: int, app_id: int | None = None) -> str:
    """Live URL of a page (https://<subdomain>.frontly.ai/<route>)."""
    return fc().page_url(_app(app_id), page_id)


@mcp.tool()
def screenshot(page_id: int, app_id: int | None = None, width: int = 1440, wait_seconds: float = 20.0,
               full_page: bool = True) -> Image:
    """Screenshot of the LIVE page as the editor user, to check the design visually. Google Sheets data can
    take 20-30 s to load (wait_seconds). Needs the optional Playwright extra."""
    import tempfile

    from .screenshot import take
    aid = _app(app_id)
    cfg = fc().config(aid)
    sub = (cfg.get("app") or {}).get("subdomain") or cfg.get("subdomain")
    route = fc().page(aid, page_id).get("route")
    with tempfile.TemporaryDirectory() as d:
        out = Path(d) / "shot.png"
        take(sub, route, out, width=width, wait=wait_seconds, full_page=full_page)
        return Image(data=out.read_bytes(), format="png")


@mcp.tool()
def duplicate_page(page_id: int, app_id: int | None = None) -> dict:
    """Duplicate a page (useful to work on a copy)."""
    return fc().duplicate_page(_app(app_id), page_id)


@mcp.tool()
def page_history(page_id: int, app_id: int | None = None) -> Any:
    """Previous versions of a page (last ~3 days)."""
    return fc().page_history(_app(app_id), page_id)


@mcp.tool()
def restore_page_version(page_id: int, version_id: int, app_id: int | None = None) -> Any:
    """Restore a previous version of a page (creates a NEW restored page; does not overwrite)."""
    return fc().restore_page_version(_app(app_id), page_id, version_id)


@mcp.tool()
def block_examples(component_id: str, limit: int = 5) -> list[dict]:
    """Live real examples of a block type (Table, Form, Stat, Chart, Kanban...) taken from your apps."""
    c = fc()
    ids = [a["id"] for a in c.list_apps(_app(None))]
    return c.block_examples(ids, component_id, limit)


@mcp.tool()
def backup_all_apps() -> list[str]:
    """Local backup (JSON) of the full config of every app."""
    return fc().backup_all(_app(None))


@mcp.tool()
def update_app_settings(changes: dict, app_id: int | None = None) -> Any:
    """Change app settings (styling, navigation, primary_color...). Send ONLY the fields to change
    (verified: partial updates do not touch other keys). Backs up first."""
    return fc().update_app_settings(_app(app_id), changes)


@mcp.tool()
def set_navigation(order: list | None = None, hidden: list | None = None, nav_type: str | None = None,
                   app_id: int | None = None, dry_run: bool = True) -> Any:
    """Navigation bar: page order and pages hidden from it (page ids, routes or names), and header/sidebar.
    Hidden pages stay reachable by URL. Writes app.navigation.pageOrder, keeping colors and logo."""
    return fc().set_navigation(_app(app_id), order=order, hidden=hidden, nav_type=nav_type, dry_run=dry_run)


@mcp.tool()
def create_app_with_ai(name: str, subdomain: str, prompt: str) -> Any:
    """EXPERIMENTAL: create a new app with Frontly's AI generator (uses Frontly AI credits)."""
    return fc().create_app(name, subdomain, ai_prompt=prompt)


@mcp.tool()
def connect_google_sheet(app_id: int, spreadsheet_id: str, tab_names: list[str] | None = None,
                         dry_run: bool = True) -> Any:
    """Import tabs of a Google Sheet (id from its URL) as data sources. Frontly inserts a `frontly_id`
    column A in each imported tab (cells shift one column right). The app must have Google connected."""
    return fc().connect_google_sheet(app_id, spreadsheet_id, tab_names, dry_run=dry_run)


@mcp.tool()
def run_quote(app_id: int, data_source_id: int, updates: dict, results: list[str]) -> Any:
    """Test a QuoteCalculator: write input cells (e.g. {"C16": 50}) and read result cells (e.g. ["N4"])."""
    return fc().quote(app_id, data_source_id, updates, results)


@mcp.tool()
def create_app(name: str, subdomain: str, copy_integrations_from: int | None = None, dry_run: bool = True) -> Any:
    """Create an EMPTY app (no AI). Google Sheets access is per app: pass copy_integrations_from=<an app with
    Google connected> or the new app cannot import sheets. With FRONTLY_ALLOWED_APPS set, creating is refused."""
    if dry_run:
        return {"dry_run": True, "would_create": {"name": name, "subdomain": subdomain,
                                                  "copy_integrations_from": copy_integrations_from}}
    return fc().create_app(name, subdomain, copy_data_integrations=copy_integrations_from is not None,
                           from_app_id=copy_integrations_from)


@mcp.tool()
def list_rows(data_source_id: int, app_id: int | None = None, page: int = 1, per_page: int = 50) -> Any:
    """Rows of a data source, read live (Google Sheets, Frontly DB...). Use it to check what a form wrote."""
    return fc().list_rows(_app(app_id), data_source_id, page=page, per_page=per_page)


@mcp.tool()
def get_row(data_source_id: int, row_id: str, app_id: int | None = None, row_id_column: str = "frontly_id") -> Any:
    """One row, by frontly_id (or by another column with row_id_column)."""
    return fc().get_row(_app(app_id), data_source_id, row_id, row_id_column)


@mcp.tool()
def create_row(data_source_id: int, values: dict, app_id: int | None = None, dry_run: bool = True) -> Any:
    """Create a row. Values are checked against the column types first (unknown columns, whole numbers, decimals
    with a dot, dates rewritten in the app's date format, yes/no, Select options); errors refuse the write."""
    return fc().create_row(_app(app_id), data_source_id, values, dry_run=dry_run)


@mcp.tool()
def update_row(data_source_id: int, row_id: str, values: dict, app_id: int | None = None,
               row_id_column: str = "frontly_id", dry_run: bool = True) -> Any:
    """Update a row; the dry run shows the current row and the changes. Same type checks as create_row."""
    return fc().update_row(_app(app_id), data_source_id, row_id, values, row_id_column, dry_run=dry_run)


@mcp.tool()
def delete_row(data_source_id: int, row_id: str, app_id: int | None = None, row_id_column: str = "frontly_id",
               dry_run: bool = True) -> Any:
    """Delete a row (no undo). The dry run shows the row that would be deleted."""
    return fc().delete_row(_app(app_id), data_source_id, row_id, row_id_column, dry_run=dry_run)


@mcp.tool()
def set_column_types(data_source_id: int, columns: dict, app_id: int | None = None, dry_run: bool = True) -> Any:
    """Column settings of a data source: {column: {"type": "text"|"integer"|"float"|"date"|"boolean",
    "componentId": "Input"|"Select"|"Switch"|"DateTimePicker", "options": [{"label","value"}]}}. Forms, filters
    and create_row use them."""
    return fc().set_column_types(_app(app_id), data_source_id, columns, dry_run=dry_run)


@mcp.tool()
def set_data_source_options(data_source_id: int, options: dict, app_id: int | None = None,
                            dry_run: bool = True) -> Any:
    """Data source settings: {"allow_public_access": true} lets signed-out visitors read it (tables, stats and
    charts on public pages show nothing without it; forms that only create rows do not need it); "title"."""
    return fc().set_data_source_options(_app(app_id), data_source_id, options, dry_run=dry_run)


@mcp.tool()
def check_page(page_id: int, app_id: int | None = None, signed_in: bool = False,
               viewports: list[str] | None = None, fill: dict | None = None, submit: str | None = None,
               expect: list[str] | None = None, absent: list[str] | None = None,
               as_user: str | None = None) -> list:
    """Visitor test of the LIVE page on desktop and phone: signed out by default (a public visitor),
    signed_in=True as the editor user, or as_user=<end user id or e-mail> signed in as that app user (to test user
    groups and data filtered by {{ user.x }}; uses FRONTLY_TEST_USER_PASSWORD, or the login link where the plan
    allows it). Optional fill ({"Field label": value}; True switches a switch on) and
    submit (button text). Reports JS errors, failed requests, 'required' messages, missing `expect` texts and
    present `absent` texts, and returns the phone screenshot.
    Submitting a form or calculator really writes data: delete test rows afterwards (delete_row)."""
    import tempfile

    from .visitor import check_page as run

    aid = _app(app_id)
    f = fc()
    sub = (f.config(aid).get("app") or {}).get("subdomain")
    out = Path(tempfile.mkdtemp(prefix="frontly-check-"))
    link = f.user_session_url(aid, int(as_user) if str(as_user).isdigit() else as_user) \
        if as_user is not None else None
    r = run(sub, f.page(aid, page_id)["route"], out, signed_in=signed_in,
            viewports=tuple(viewports or ("desktop", "phone")), fill=fill, submit=submit, expect=expect,
            login_link=link, absent=absent)
    for v in r["viewports"].values():
        v["text"] = v["text"][:1500]
    shot = (r["viewports"].get("phone") or next(iter(r["viewports"].values())))["screenshot"]
    return [json.dumps(r, ensure_ascii=False, indent=1), Image(path=shot)]


@mcp.tool()
def pull_app(app_id: int | None = None, base_dir: str = "apps") -> Any:
    """Apps as code: write the app's pages (one JSON per page), settings (secrets removed) and data sources
    (no rows) under <base_dir>/<subdomain>/."""
    from . import appcode
    return appcode.pull(fc(), _app(app_id), base_dir)


@mcp.tool()
def diff_app(app_id: int | None = None, base_dir: str = "apps") -> Any:
    """Compare the local page files with the live app: changed pages (block-level), new local files, pages
    missing locally, app settings that differ."""
    from . import appcode
    return appcode.diff(fc(), _app(app_id), base_dir)


@mcp.tool()
def push_app(app_id: int | None = None, base_dir: str = "apps", pages: list[str] | None = None,
             dry_run: bool = True) -> Any:
    """Save the changed pages from the local files through save_page (validation + backup). App settings and
    data sources are never pushed."""
    from . import appcode
    return appcode.push(fc(), _app(app_id), base_dir, pages=pages, dry_run=dry_run)


# ------------------------------------------------------------------ users and access
@mcp.tool()
def list_users(app_id: int | None = None) -> list[dict]:
    """App users (owner, admins, end users) with their groups in this app. Contains personal data: do not
    copy it into public files."""
    return fc().list_users(_app(app_id))


@mcp.tool()
def create_user(email: str, first_name: str = "", last_name: str = "", groups: list | None = None,
                fields: dict | None = None, app_id: int | None = None, dry_run: bool = True) -> dict:
    """Create an END USER (role user) of the app with user groups (names or ids) and custom user field values.
    No password is returned: sign in as the user with check_page(as_user=id) or user_login_link. Test users:
    invented names and @example.com addresses. dry_run=True by default."""
    return fc().create_user(_app(app_id), email, first_name, last_name, groups=groups, fields=fields,
                            dry_run=dry_run)


@mcp.tool()
def update_user(user_id: int, first_name: str | None = None, last_name: str | None = None,
                groups: list | None = None, fields: dict | None = None, app_id: int | None = None,
                dry_run: bool = True) -> dict:
    """Change an end user's name, groups in this app (the list replaces them) or custom field values."""
    return fc().update_user(_app(app_id), user_id, first_name, last_name, groups=groups, fields=fields,
                            dry_run=dry_run)


@mcp.tool()
def delete_user(user_id: int, confirm_email: str | None = None, app_id: int | None = None,
                dry_run: bool = True) -> dict:
    """Delete an end user (irreversible). Only users created in this session, or with confirm_email equal to the
    user's e-mail AND the owner's explicit approval. Never owners or admins."""
    return fc().delete_user(_app(app_id), user_id, confirm_email=confirm_email, dry_run=dry_run)


@mcp.tool()
def user_login_link(user_id: int, app_id: int | None = None) -> str:
    """One-click login link of an end user (the editor's "Get Login Link"). It signs in as that user: share it
    only with that user, never put it in files or logs."""
    return fc().user_login_link(_app(app_id), user_id)


@mcp.tool()
def set_user_groups(groups: list[dict], app_id: int | None = None, dry_run: bool = True) -> dict:
    """Define ALL user groups of the app: [{"name": "Managers", "defaultPage": "<route>", "conditions": [...]}].
    Existing groups keep their id (matched by name); groups left out are removed. Then use set_page_access,
    block `userGroups`, create_user(groups=...). A signed-in user with NO group sees every page."""
    return fc().set_user_groups(_app(app_id), groups, dry_run=dry_run)


@mcp.tool()
def set_page_access(page: str, groups: list | None = None, require_login: bool | None = None,
                    app_id: int | None = None, dry_run: bool = True) -> dict:
    """Limit a page (id, route or name) to user groups (names or ids; empty = every signed-in user) and
    optionally set requireLogin. Pages with groups also disappear from the navigation of other users."""
    return fc().set_page_access(_app(app_id), page, groups, require_login=require_login, dry_run=dry_run)


@mcp.tool()
def set_user_fields(fields: list[dict], app_id: int | None = None, dry_run: bool = True) -> dict:
    """Define ALL custom user fields: [{"name": "Team", "type": "Input"|"Select"|"DateTimePicker"|"Switch",
    "options": [{"label","value"}], "defaultValue", "includeInSignup": bool, "editableByUser": bool}].
    Read them in pages as {{ user.<name> }}."""
    return fc().set_user_fields(_app(app_id), fields, dry_run=dry_run)


@mcp.tool()
def set_signup_settings(authentication: dict | None = None, default_group: str | None = None,
                        login_action: list | None = None, signup_action: list | None = None,
                        app_id: int | None = None, dry_run: bool = True) -> dict:
    """Login and sign-up: authentication {enableSignup, requireTerms, termsText, termsLinkText, termsLink,
    loginHeader, signupHeader, emailLabel, passwordLabel, ...} (merged), default_group for new sign-ups ("" =
    none), login_action / signup_action = list of action steps run after login / sign-up."""
    return fc().set_signup_settings(_app(app_id), authentication=authentication, default_group=default_group,
                                    login_action=login_action, signup_action=signup_action, dry_run=dry_run)


# ------------------------------------------------------------------ relations and fields
@mcp.tool()
def list_relations(app_id: int | None = None) -> list[dict]:
    """Data relations (parent -> child data sources) and the relation columns each adds to the child
    (`<child column>__<parent column>`, usable in tables, cards and {{ record.x }})."""
    return fc().list_relations(_app(app_id))


@mcp.tool()
def set_relations(relations: list[dict], app_id: int | None = None, dry_run: bool = True) -> dict:
    """Define ALL data relations: [{"parent": "Projects", "parent_column": "Code", "child": "Tasks",
    "child_column": "Project", "display_column": "Project"}] (data sources by id or title). A child row belongs to the
    parent row whose parent_column equals its child_column. Left-out relations are removed. dry_run=True by default."""
    return fc().set_relations(_app(app_id), relations, dry_run=dry_run)


@mcp.tool()
def refresh_fields(data_source: str, auto_detect_types: bool = False, disable_new_fields: bool = False,
                   app_id: int | None = None, dry_run: bool = True) -> dict:
    """Re-read a data source's headers after its Google Sheet changed (the editor's "Refresh Fields"). The dry run
    compares live and stored headers. auto_detect_types=True overwrites column types already set."""
    ref = int(data_source) if str(data_source).isdigit() else data_source
    return fc().refresh_fields(_app(app_id), ref, auto_detect_types=auto_detect_types,
                               disable_new_fields=disable_new_fields, dry_run=dry_run)


# ------------------------------------------------------------------ custom blocks
@mcp.tool()
def list_custom_blocks(app_id: int | None = None) -> list[dict]:
    """Custom blocks of the app: id, name, kind (standard / reusable / repeating) and the pages using them."""
    return fc().list_custom_blocks(_app(app_id))


@mcp.tool()
def get_custom_block(custom_block: str, app_id: int | None = None) -> dict:
    """Full JSON of a custom block (id or name): blocks and actions."""
    ref = int(custom_block) if str(custom_block).isdigit() else custom_block
    return fc().get_custom_block(_app(app_id), ref)


@mcp.tool()
def create_custom_block(name: str, layout: list, kind: str = "standard", description: str = "",
                        app_id: int | None = None, dry_run: bool = True) -> dict:
    """Create a custom block from a compact layout (same format as compose_page). kind (fixed forever):
    "standard" = content of a MODAL step (compose step {"modal": "<name>"}); "reusable" = placed on pages with
    {"custom_block": "<name>"}; "repeating" = drawn once per record of a data source, texts use {{ record.x }},
    placed with {"custom_block": "<name>", "spreadsheet": <id>, "resultsPerPage": 10}. dry_run=True by default."""
    return fc().create_custom_block(_app(app_id), name, layout=layout, kind=kind, description=description,
                                    dry_run=dry_run)


@mcp.tool()
def update_custom_block(custom_block: str, layout: list | None = None, name: str | None = None,
                        description: str | None = None, app_id: int | None = None, dry_run: bool = True) -> dict:
    """Replace a custom block's content with a new layout and/or rename it. Every page using it changes."""
    ref = int(custom_block) if str(custom_block).isdigit() else custom_block
    return fc().update_custom_block(_app(app_id), ref, layout=layout, name=name, description=description,
                                    dry_run=dry_run)


@mcp.tool()
def delete_custom_block(custom_block: str, confirm_name: str | None = None, app_id: int | None = None,
                        dry_run: bool = True) -> dict:
    """Delete a custom block (irreversible). Refused while a page uses it; only blocks created in this session or
    with confirm_name = its exact name AND the owner's approval."""
    ref = int(custom_block) if str(custom_block).isdigit() else custom_block
    return fc().delete_custom_block(_app(app_id), ref, confirm_name=confirm_name, dry_run=dry_run)


# ------------------------------------------------------------------ scaffold
@mcp.tool()
def scaffold_crud(data_source: str, title: str | None = None, route: str | None = None,
                  columns: list | None = None, fields: list | None = None, allow: dict | None = None,
                  groups: list | None = None, require_login: bool = True, filters: dict | None = None,
                  view: str = "table", theme: str | None = "modern-light", update_existing: bool = False,
                  app_id: int | None = None, dry_run: bool = True) -> dict:
    """List, detail and form pages plus navigation for one data source (id or title), in one call.

    <route> (list: Table, or view="cards" = a repeating custom block; click opens the detail), <route>-detail
    (InfoList + Back/Edit/Delete) and <route>-form (create form, or edit form with ?id=). columns: list columns
    (relation columns like "Project__Client" allowed); fields: detail and form fields (default all columns).
    allow: {"create": True, "edit": True, "delete": False}. groups: user groups allowed (pages need login).
    filters: hidden filters of the list, e.g. {"Owner": "{{ user.first_name }}"}. The list page goes in the
    navigation, the others are hidden. Existing routes are refused unless update_existing. dry_run=True by default."""
    ref = int(data_source) if str(data_source).isdigit() else data_source
    return fc().scaffold_crud(_app(app_id), ref, title=title, route=route, columns=columns, fields=fields,
                              allow=allow, groups=groups, require_login=require_login, filters=filters, view=view,
                              theme=theme, update_existing=update_existing, dry_run=dry_run)


# ------------------------------------------------------------------ translations
@mcp.tool()
def list_translations(category: str | None = None, only_set: bool = False, app_id: int | None = None) -> dict:
    """Frontly's built-in public texts (search, filters, validation messages, notifications, detail view buttons,
    calendar days, user menu, profile, operators): key, English default, the app's translation. category filters
    (e.g. "Validation"); only_set lists only the translated ones. Your own texts (titles, labels, buttons) are not
    here: write them in the pages."""
    return fc().list_translations(_app(app_id), category=category, only_set=only_set)


@mcp.tool()
def set_translations(translations: dict, replace: bool = False, app_id: int | None = None,
                     dry_run: bool = True) -> dict:
    """Translate built-in texts: {key: text}, merged with the current ones (replace=True: the whole set). An empty
    text removes a translation. Keys from list_translations, e.g. {"validationRequired": "Este campo es
    obligatorio.", "searchText": "Buscar"}. dry_run=True by default."""
    return fc().set_translations(_app(app_id), translations, replace=replace, dry_run=dry_run)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
