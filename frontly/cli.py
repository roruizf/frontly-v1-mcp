"""CLI for Frontly V1.  Usage: frontly --help   (or python -m frontly.cli --help)

Every write command is a dry run unless --yes is given (except page-create / page-duplicate / recreate).
JSON arguments (block, changes) accept inline JSON or @file.json.
"""
from __future__ import annotations

import argparse

import httpx
import json
import os
import sys
from pathlib import Path

from .client import Frontly, FrontlyError, decrypt


def out(x) -> None:
    print(json.dumps(x, indent=2, ensure_ascii=False))


def load_json(arg: str):
    if arg.startswith("@"):
        return json.loads(Path(arg[1:]).read_text(encoding="utf-8"))
    p = Path(arg)
    if p.suffix == ".json" and p.is_file():
        return json.loads(p.read_text(encoding="utf-8"))
    return json.loads(arg)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="frontly", description="Unofficial CLI for Frontly V1 (app.frontly.ai).")
    p.add_argument("--app", type=int, default=os.environ.get("FRONTLY_APP_ID"),
                   help="app_id (or FRONTLY_APP_ID)")
    sub = p.add_subparsers(dest="cmd", required=True, metavar="command")

    def cmd(name, help_, *args):
        sp = sub.add_parser(name, help=help_)
        for a in args:
            a(sp)
        return sp

    page_id = lambda sp: sp.add_argument("page_id", type=int)  # noqa: E731
    yes = lambda sp: sp.add_argument("--yes", action="store_true", help="really write (otherwise dry run)")  # noqa: E731

    # read
    cmd("apps", "list apps")
    cmd("app", "app summary (pages)")
    cmd("config", "full decrypted config (contains integration keys: do not share)")
    cmd("sources", "data sources with headers", lambda sp: sp.add_argument("--sample", type=int, default=0))
    cmd("page-get", "page JSON", page_id, lambda sp: sp.add_argument("-o", "--output"))
    cmd("page-url", "live URL of a page", page_id)
    cmd("page-history", "previous versions (server side, ~3 days)", page_id)
    cmd("blocks", "live examples of a block type from your apps",
        lambda sp: sp.add_argument("component_id"), lambda sp: sp.add_argument("--limit", type=int, default=3))
    cmd("block-ref", "catalog: props and examples of a block or action step",
        lambda sp: sp.add_argument("name", nargs="?"))
    cmd("themes", "list themes")
    # validate / write
    cmd("validate", "validate a page JSON file (errors + warnings)", lambda sp: sp.add_argument("file"))
    cmd("page-save", "save a whole page from a JSON file (shows the diff)", lambda sp: sp.add_argument("file"), yes)
    cmd("page-create", "create an empty page", lambda sp: sp.add_argument("name"), lambda sp: sp.add_argument("route"))
    cmd("page-duplicate", "duplicate a page", page_id)
    cmd("page-delete", "delete a page (hard delete; needs the exact name)", page_id,
        lambda sp: sp.add_argument("--confirm-name", required=True), yes)
    cmd("block-add", "add a block (JSON or @file)", page_id, lambda sp: sp.add_argument("block"), yes)
    cmd("block-update", "change block properties (JSON or @file; null removes)", page_id,
        lambda sp: sp.add_argument("block_id", type=int), lambda sp: sp.add_argument("changes"), yes)
    cmd("block-remove", "remove a block (and its children)", page_id,
        lambda sp: sp.add_argument("block_id", type=int), yes)
    cmd("theme-apply", "apply a theme to a page", page_id, lambda sp: sp.add_argument("theme"),
        lambda sp: sp.add_argument("--app-styling", action="store_true", help="also app-wide styling"),
        lambda sp: sp.add_argument("--overwrite", action="store_true"), yes)
    cmd("app-settings", "partial app settings update (JSON or @file)", lambda sp: sp.add_argument("changes"), yes)
    cmd("navigation", "navigation bar: page order and hidden pages (ids, routes or names, comma-separated)",
        lambda sp: sp.add_argument("--order", default=""), lambda sp: sp.add_argument("--hidden"),
        lambda sp: sp.add_argument("--type", choices=["header", "sidebar"]), yes)
    # backups
    cmd("backup", "back up the current app")
    cmd("backup-all", "back up all apps")
    cmd("backups", "list local backups", lambda sp: sp.add_argument("--page", type=int),
        lambda sp: sp.add_argument("--limit", type=int, default=20))
    cmd("rollback", "restore a page in place from a local backup", page_id,
        lambda sp: sp.add_argument("backup"), yes)
    cmd("recreate", "recreate a deleted page from a local backup (new id)", page_id,
        lambda sp: sp.add_argument("backup"), lambda sp: sp.add_argument("--route"),
        lambda sp: sp.add_argument("--name"))
    cmd("screenshot", "screenshot of the live page (needs Playwright)", page_id,
        lambda sp: sp.add_argument("-o", "--output", default="screenshot.png"),
        lambda sp: sp.add_argument("--wait", type=float, default=20.0),
        lambda sp: sp.add_argument("--width", type=int, default=1440))
    cmd("decrypt", "decrypt a saved /config/ response (offline)", lambda sp: sp.add_argument("file"))
    # build
    cmd("compose", "replace a page with a compact layout (JSON list or @file; see the Building pages guide)",
        page_id, lambda sp: sp.add_argument("layout"), lambda sp: sp.add_argument("--theme"), yes)
    cmd("app-create", "create an app (empty, or with Frontly's AI generator)",
        lambda sp: sp.add_argument("name"), lambda sp: sp.add_argument("subdomain"),
        lambda sp: sp.add_argument("--copy-integrations-from", type=int, metavar="APP_ID",
                                   help="copy data integrations (Google Sheets access) from this app"),
        lambda sp: sp.add_argument("--ai-prompt", help="use Frontly's AI generator (uses Frontly AI credits)"), yes)
    # data
    ds = lambda sp: sp.add_argument("data_source", type=int, help="data source id (frontly sources)")  # noqa: E731
    row = lambda sp: sp.add_argument("row_id", help="frontly_id of the row (or --column value)")  # noqa: E731
    col = lambda sp: sp.add_argument("--column", default="frontly_id", help="column that identifies the row")  # noqa: E731
    cmd("sheet-connect", "import tabs of a Google Sheet as data sources",
        lambda sp: sp.add_argument("spreadsheet_id"),
        lambda sp: sp.add_argument("--tabs", help="comma-separated tab names (default: all not yet connected)"), yes)
    cmd("column-types", "set column types/options of a data source (JSON {column: {type, componentId, options}})",
        ds, lambda sp: sp.add_argument("columns"), yes)
    cmd("source-options", "data source settings: JSON {\"allow_public_access\": true} or {\"title\": ...}", ds,
        lambda sp: sp.add_argument("options"), yes)
    cmd("rows", "rows of a data source, live", ds, lambda sp: sp.add_argument("--page", type=int, default=1),
        lambda sp: sp.add_argument("--per-page", type=int, default=50))
    cmd("row-get", "one row", ds, row, col)
    cmd("row-create", "create a row (JSON values; checked against the column types)", ds,
        lambda sp: sp.add_argument("values"), yes)
    cmd("row-update", "update a row (JSON values; shows the changes)", ds, row,
        lambda sp: sp.add_argument("values"), col, yes)
    cmd("row-delete", "delete a row (shows it first)", ds, row, col, yes)
    cmd("quote", "test a QuoteCalculator sheet: WRITES the input cells, reads the result cells", ds,
        lambda sp: sp.add_argument("updates", help='JSON, e.g. {"C16": 50}'),
        lambda sp: sp.add_argument("results", help="comma-separated cells, e.g. N4,N5"))
    # check
    cmd("check-page", "visitor test of a live page: desktop + phone, optional fill and submit (needs Playwright)",
        page_id, lambda sp: sp.add_argument("-o", "--output-dir", default="visitor-check"),
        lambda sp: sp.add_argument("--signed-in", action="store_true", help="as the editor user (default: public)"),
        lambda sp: sp.add_argument("--viewports", default="desktop,phone"),
        lambda sp: sp.add_argument("--fill", help='JSON {"Field label": value} or @file'),
        lambda sp: sp.add_argument("--submit", help="text of the button to press"),
        lambda sp: sp.add_argument("--expect", action="append", help="text that must be visible at the end"),
        lambda sp: sp.add_argument("--absent", action="append", help="text that must NOT be visible"),
        lambda sp: sp.add_argument("--as-user", help="visit signed in as this end user (id or e-mail; uses "
                                   "FRONTLY_TEST_USER_PASSWORD)"))
    # users and access
    uid = lambda sp: sp.add_argument("user_id", type=int)  # noqa: E731
    groups = lambda sp: sp.add_argument("--groups", help="comma-separated group names or ids")  # noqa: E731
    cmd("users", "app users and their groups (personal data: keep out of public files)")
    cmd("user-create", "create an end user (no password is shown; use user-link)", lambda sp: sp.add_argument("email"),
        lambda sp: sp.add_argument("--first-name", default=""), lambda sp: sp.add_argument("--last-name", default=""),
        groups, lambda sp: sp.add_argument("--fields", help="JSON {custom field: value}"), yes)
    cmd("user-update", "change an end user's name, groups (replaced) or custom fields", uid,
        lambda sp: sp.add_argument("--first-name"), lambda sp: sp.add_argument("--last-name"), groups,
        lambda sp: sp.add_argument("--fields"), yes)
    cmd("user-delete", "delete an end user (irreversible; needs the exact e-mail)", uid,
        lambda sp: sp.add_argument("--confirm-email", required=True), yes)
    cmd("user-link", "one-click login link of an end user (signs in as them: do not share)", uid)
    cmd("user-groups", "define ALL user groups: JSON [{name, defaultPage, conditions}] or @file",
        lambda sp: sp.add_argument("groups"), yes)
    cmd("page-access", "limit a page to user groups (no --groups = every signed-in user)",
        lambda sp: sp.add_argument("page", help="page id, route or name"), groups,
        lambda sp: sp.add_argument("--require-login", choices=["yes", "no"]), yes)
    cmd("user-fields", "define ALL custom user fields: JSON [{name, type, options, ...}] or @file",
        lambda sp: sp.add_argument("fields"), yes)
    cmd("signup", "login and sign-up settings", lambda sp: sp.add_argument("--auth", help="JSON authentication keys"),
        lambda sp: sp.add_argument("--default-group"),
        lambda sp: sp.add_argument("--login-action", help="JSON list of steps"),
        lambda sp: sp.add_argument("--signup-action", help="JSON list of steps"), yes)
    # relations and fields
    cmd("relations", "data relations and the relation columns they add")
    cmd("relations-set", "define ALL data relations: JSON [{parent, parent_column, child, child_column, "
        "display_column}] or @file", lambda sp: sp.add_argument("relations"), yes)
    cmd("fields-refresh", "re-read a data source's headers after the sheet changed",
        lambda sp: sp.add_argument("data_source", help="id or title"),
        lambda sp: sp.add_argument("--auto-detect-types", action="store_true",
                                   help="overwrite column types (off: keep them)"),
        lambda sp: sp.add_argument("--disable-new-fields", action="store_true"), yes)
    # translations
    cmd("translations", "built-in public texts: key, English default, translation",
        lambda sp: sp.add_argument("--category"), lambda sp: sp.add_argument("--only-set", action="store_true"))
    cmd("translations-set", "translate built-in texts: JSON {key: text} or @file (empty text removes)",
        lambda sp: sp.add_argument("translations"),
        lambda sp: sp.add_argument("--replace", action="store_true", help="the JSON becomes the whole set"), yes)
    # scaffold
    cmd("scaffold-crud", "list, detail and form pages + navigation for one data source",
        lambda sp: sp.add_argument("data_source", help="id or title"), lambda sp: sp.add_argument("--title"),
        lambda sp: sp.add_argument("--route"),
        lambda sp: sp.add_argument("--columns", help="comma-separated list columns"),
        lambda sp: sp.add_argument("--fields", help="comma-separated detail/form fields"),
        lambda sp: sp.add_argument("--no-create", action="store_true"),
        lambda sp: sp.add_argument("--no-edit", action="store_true"),
        lambda sp: sp.add_argument("--delete", action="store_true", help="allow deleting from the detail page"),
        lambda sp: sp.add_argument("--groups", help="comma-separated user groups (ids or names)"),
        lambda sp: sp.add_argument("--public", action="store_true", help="no login (only without --groups)"),
        lambda sp: sp.add_argument("--filters", help='JSON, e.g. {"Owner": "{{ user.first_name }}"}'),
        lambda sp: sp.add_argument("--view", choices=["table", "cards"], default="table"),
        lambda sp: sp.add_argument("--update-existing", action="store_true"), yes)
    # custom blocks
    cbref = lambda sp: sp.add_argument("custom_block", help="id or name")  # noqa: E731
    cmd("custom-blocks", "custom blocks: id, name, kind, pages using them")
    cmd("custom-block-get", "full JSON of a custom block", cbref)
    cmd("custom-block-create", "create a custom block from a compact layout (JSON list or @file)",
        lambda sp: sp.add_argument("name"), lambda sp: sp.add_argument("layout"),
        lambda sp: sp.add_argument("--kind", choices=["standard", "reusable", "repeating"], default="standard"),
        lambda sp: sp.add_argument("--description", default=""), yes)
    cmd("custom-block-update", "replace a custom block's content (layout) and/or name", cbref,
        lambda sp: sp.add_argument("--layout"), lambda sp: sp.add_argument("--name"),
        lambda sp: sp.add_argument("--description"), yes)
    cmd("custom-block-delete", "delete a custom block (refused while used; needs the exact name)", cbref,
        lambda sp: sp.add_argument("--confirm-name", required=True), yes)
    # apps as code
    base = lambda sp: sp.add_argument("--dir", default="apps", help="base folder (default: apps/)")  # noqa: E731
    cmd("pull", "write the app's pages, settings and data sources as JSON files", base)
    cmd("diff", "compare the local files with the live app", base)
    cmd("push", "save changed pages from the local files (validated, backed up)", base,
        lambda sp: sp.add_argument("--pages", help="comma-separated page files or routes (default: all changed)"),
        yes)
    return p


def main(argv=None) -> int:
    a = build_parser().parse_args(argv)
    try:
        if a.cmd == "decrypt":
            raw = Path(a.file).read_text().strip()
            if raw.startswith('"'):
                raw = json.loads(raw)
            out(decrypt(raw))
            return 0
        if a.cmd == "block-ref":
            from .server import block_reference_text
            print(block_reference_text(a.name))
            return 0
        if a.cmd == "themes":
            from .themes import list_themes
            out(list_themes())
            return 0
        f = Frontly()
        if a.app is None:
            raise FrontlyError("Pass --app or set FRONTLY_APP_ID")
        app = int(a.app)
        dry = not getattr(a, "yes", False)
        c = a.cmd
        if c == "apps":
            out(f.list_apps(app))
        elif c == "config":
            out(f.config(app))
        elif c == "app":
            out([{"id": pg["id"], "name": pg.get("name"), "route": pg.get("route"),
                  "blocks": len(pg.get("blocks", []) or [])} for pg in f.pages(app)])
        elif c == "sources":
            out(f.data_sources(app, sample_rows=a.sample))
        elif c == "page-get":
            pg = f.page(app, a.page_id)
            if a.output:
                Path(a.output).write_text(json.dumps(pg, indent=2, ensure_ascii=False), encoding="utf-8")
                print(f"saved to {a.output}")
            else:
                out(pg)
        elif c == "page-url":
            print(f.page_url(app, a.page_id))
        elif c == "page-history":
            out(f.page_history(app, a.page_id))
        elif c == "blocks":
            out(f.block_examples([x["id"] for x in f.list_apps(app)], a.component_id, a.limit))
        elif c == "validate":
            errs, warns = f.validate_page(load_json(a.file), app)
            out({"errors": errs, "warnings": warns})
            return 1 if errs else 0
        elif c == "page-save":
            out(f.save_page(app, load_json(a.file), dry_run=dry))
        elif c == "page-create":
            out(f.create_page(app, a.name, a.route))
        elif c == "page-duplicate":
            out(f.duplicate_page(app, a.page_id))
        elif c == "page-delete":
            if dry:
                pg = f.page(app, a.page_id)
                out({"dry_run": True, "would_delete": {"id": pg["id"], "name": pg.get("name")},
                     "name_matches": pg.get("name") == a.confirm_name})
            else:
                out(f.delete_page(app, a.page_id, confirm_name=a.confirm_name))
        elif c == "block-add":
            out(f.add_block(app, a.page_id, load_json(a.block), dry_run=dry))
        elif c == "block-update":
            out(f.update_block(app, a.page_id, a.block_id, load_json(a.changes), dry_run=dry))
        elif c == "block-remove":
            out(f.remove_block(app, a.page_id, a.block_id, dry_run=dry))
        elif c == "theme-apply":
            out(f.apply_theme(app, a.page_id, a.theme, apply_app_styling=a.app_styling,
                              overwrite=a.overwrite, dry_run=dry))
        elif c == "app-settings":
            changes = load_json(a.changes)
            out({"dry_run": True, "changes": changes} if dry else f.update_app_settings(app, changes))
        elif c == "navigation":
            split = lambda v: [x.strip() for x in v.split(",") if x.strip()]  # noqa: E731
            out(f.set_navigation(app, order=split(a.order), hidden=None if a.hidden is None else split(a.hidden),
                                 nav_type=a.type, dry_run=dry))
        elif c == "backup":
            print(f.backup(app))
        elif c == "backup-all":
            out(f.backup_all(app))
        elif c == "backups":
            out(f.list_backups(app, a.page, a.limit))
        elif c == "rollback":
            out(f.rollback_page(app, a.page_id, a.backup, dry_run=dry))
        elif c == "recreate":
            out(f.recreate_page(app, a.page_id, a.backup, route=a.route, name=a.name))
        elif c == "screenshot":
            from .screenshot import take
            cfg = f.config(app)
            sub = (cfg.get("app") or {}).get("subdomain") or cfg.get("subdomain")
            out(take(sub, f.page(app, a.page_id)["route"], a.output, width=a.width, wait=a.wait))
        elif c == "compose":
            out(f.compose_page(app, a.page_id, load_json(a.layout), theme=a.theme, dry_run=dry))
        elif c == "app-create":
            body = {"name": a.name, "subdomain": a.subdomain,
                    "copy_data_integrations_from": a.copy_integrations_from, "ai_prompt": bool(a.ai_prompt)}
            out({"dry_run": True, "would_create": body} if dry else f.create_app(
                a.name, a.subdomain, ai_prompt=a.ai_prompt,
                copy_data_integrations=a.copy_integrations_from is not None,
                from_app_id=a.copy_integrations_from))
        elif c == "sheet-connect":
            tabs = [t.strip() for t in a.tabs.split(",")] if a.tabs else None
            out(f.connect_google_sheet(app, a.spreadsheet_id, tabs, dry_run=dry))
        elif c == "column-types":
            out(f.set_column_types(app, a.data_source, load_json(a.columns), dry_run=dry))
        elif c == "source-options":
            out(f.set_data_source_options(app, a.data_source, load_json(a.options), dry_run=dry))
        elif c == "rows":
            out(f.list_rows(app, a.data_source, page=a.page, per_page=a.per_page))
        elif c == "row-get":
            out(f.get_row(app, a.data_source, a.row_id, a.column))
        elif c == "row-create":
            out(f.create_row(app, a.data_source, load_json(a.values), dry_run=dry))
        elif c == "row-update":
            out(f.update_row(app, a.data_source, a.row_id, load_json(a.values), a.column, dry_run=dry))
        elif c == "row-delete":
            out(f.delete_row(app, a.data_source, a.row_id, a.column, dry_run=dry))
        elif c == "quote":
            out(f.quote(app, a.data_source, load_json(a.updates), [x.strip() for x in a.results.split(",")]))
        elif c == "check-page":
            from .visitor import check_page
            cfg = f.config(app)
            sub = (cfg.get("app") or {}).get("subdomain")
            r = check_page(sub, f.page(app, a.page_id)["route"], a.output_dir, signed_in=a.signed_in,
                           viewports=tuple(v.strip() for v in a.viewports.split(",")),
                           fill=load_json(a.fill) if a.fill else None, submit=a.submit, expect=a.expect,
                           absent=a.absent,
                           login_link=None if a.as_user is None else f.user_session_url(
                               app, int(a.as_user) if a.as_user.isdigit() else a.as_user))
            for v in r["viewports"].values():
                v["text"] = v["text"][:400] + ("…" if len(v["text"]) > 400 else "")
            out(r)
            return 0 if r["ok"] else 1
        elif c == "users":
            out(f.list_users(app))
        elif c in ("user-create", "user-update"):
            split = lambda v: None if v is None else [x.strip() for x in v.split(",") if x.strip()]  # noqa: E731
            fields = load_json(a.fields) if a.fields else None
            if c == "user-create":
                out(f.create_user(app, a.email, a.first_name, a.last_name, groups=split(a.groups) or [],
                                  fields=fields, dry_run=dry))
            else:
                out(f.update_user(app, a.user_id, a.first_name, a.last_name, groups=split(a.groups),
                                  fields=fields, dry_run=dry))
        elif c == "user-delete":
            out(f.delete_user(app, a.user_id, confirm_email=a.confirm_email, dry_run=dry))
        elif c == "user-link":
            print(f.user_login_link(app, a.user_id))
        elif c == "user-groups":
            out(f.set_user_groups(app, load_json(a.groups), dry_run=dry))
        elif c == "page-access":
            pref = int(a.page) if a.page.isdigit() else a.page
            gs = [x.strip() for x in a.groups.split(",") if x.strip()] if a.groups else []
            rl = None if a.require_login is None else a.require_login == "yes"
            out(f.set_page_access(app, pref, gs, require_login=rl, dry_run=dry))
        elif c == "user-fields":
            out(f.set_user_fields(app, load_json(a.fields), dry_run=dry))
        elif c == "signup":
            out(f.set_signup_settings(app, authentication=load_json(a.auth) if a.auth else None,
                                      default_group=a.default_group,
                                      login_action=load_json(a.login_action) if a.login_action else None,
                                      signup_action=load_json(a.signup_action) if a.signup_action else None,
                                      dry_run=dry))
        elif c == "relations":
            out(f.list_relations(app))
        elif c == "relations-set":
            out(f.set_relations(app, load_json(a.relations), dry_run=dry))
        elif c == "fields-refresh":
            ref = int(a.data_source) if a.data_source.isdigit() else a.data_source
            out(f.refresh_fields(app, ref, auto_detect_types=a.auto_detect_types,
                                 disable_new_fields=a.disable_new_fields, dry_run=dry))
        elif c == "translations":
            out(f.list_translations(app, category=a.category, only_set=a.only_set))
        elif c == "translations-set":
            out(f.set_translations(app, load_json(a.translations), replace=a.replace, dry_run=dry))
        elif c == "scaffold-crud":
            split = lambda v: [x.strip() for x in v.split(",") if x.strip()] if v else None  # noqa: E731
            ds = int(a.data_source) if a.data_source.isdigit() else a.data_source
            out(f.scaffold_crud(app, ds, title=a.title, route=a.route, columns=split(a.columns),
                                fields=split(a.fields), allow={"create": not a.no_create, "edit": not a.no_edit,
                                                               "delete": a.delete},
                                groups=split(a.groups), require_login=not a.public,
                                filters=load_json(a.filters) if a.filters else None, view=a.view,
                                update_existing=a.update_existing, dry_run=dry))
        elif c.startswith("custom-block"):
            ref = getattr(a, "custom_block", None)
            ref = int(ref) if ref and ref.isdigit() else ref
            if c == "custom-blocks":
                out(f.list_custom_blocks(app))
            elif c == "custom-block-get":
                out(f.get_custom_block(app, ref))
            elif c == "custom-block-create":
                out(f.create_custom_block(app, a.name, layout=load_json(a.layout), kind=a.kind,
                                          description=a.description, dry_run=dry))
            elif c == "custom-block-update":
                out(f.update_custom_block(app, ref, layout=load_json(a.layout) if a.layout else None, name=a.name,
                                          description=a.description, dry_run=dry))
            else:
                out(f.delete_custom_block(app, ref, confirm_name=a.confirm_name, dry_run=dry))
        elif c in ("pull", "diff", "push"):
            from . import appcode
            if c == "pull":
                out(appcode.pull(f, app, a.dir))
            elif c == "diff":
                out(appcode.diff(f, app, a.dir))
            else:
                pages = [x.strip() for x in a.pages.split(",")] if a.pages else None
                out(appcode.push(f, app, a.dir, pages=pages, dry_run=dry))
    except (FrontlyError, ValueError, RuntimeError, FileNotFoundError, httpx.HTTPError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
