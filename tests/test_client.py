"""Offline tests for frontly.client using httpx.MockTransport (no network, no real token)."""
from __future__ import annotations

import base64
import json

import httpx
import pytest
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

from frontly import client as fclient
from frontly.client import CONFIG_KEY, Frontly, FrontlyError, decrypt


def encrypt(obj) -> str:
    padder = padding.PKCS7(128).padder()
    data = padder.update(json.dumps(obj).encode()) + padder.finalize()
    enc = Cipher(algorithms.AES(CONFIG_KEY), modes.ECB()).encryptor()
    return base64.b64encode(enc.update(data) + enc.finalize()).decode()


def make_config():
    return {
        "app": {"id": 1, "name": "Test", "primary_color": "#000", "subdomain": "test",
                "data_relations": [{"id": 1, "sheet1": 11, "sheet2": 10, "column1": "frontly_id",
                                    "column2": "wall_id", "relationId": ""}]},
        "apps": [{"id": 1, "name": "Test", "subdomain": "test"}],
        "spreadsheets": [{"id": 10, "title": "Layers", "headers": ["frontly_id", "name", "thickness", "wall_id"]},
                         {"id": 11, "title": "Walls", "headers": ["frontly_id", "wall", "U"]}],
        "pages": [
            {"id": 100, "name": "Home", "route": "home", "newLayoutSystem": True,
             "blocks": [
                 {"id": 1, "componentId": "Row", "layoutParent": None},
                 {"id": 2, "componentId": "Text", "text": "hi", "layoutParent": 1},
                 {"id": 3, "componentId": "Table", "spreadsheet": 10,
                  "columnData": {"order": ["name"], "config": {}}},
             ],
             "actions": [{"id": 1, "label": "Go", "steps": [{"id": 1, "type": "NAVIGATE", "page": 100}]}]},
            {"id": 101, "name": "Old", "route": "old", "deleted_at": "2026-01-01"},
        ],
    }


class FakeServer:
    def __init__(self):
        self.cfg = make_config()
        self.calls: list[tuple[str, str, dict | None]] = []
        self.next_id = 200

    def __call__(self, req: httpx.Request) -> httpx.Response:
        body = json.loads(req.content) if req.content else None
        self.calls.append((req.method, req.url.path, body))
        assert req.headers["Authorization"] == "Token test-token"
        assert req.url.params["domain"] == "app.frontly.ai"
        path = req.url.path
        if req.method == "GET" and path == "/config/":
            return httpx.Response(200, json=encrypt(self.cfg))
        if req.method == "POST" and path == "/page/":
            self.cfg["pages"] = [body if p["id"] == body["id"] else p for p in self.cfg["pages"]]
            return httpx.Response(200, json={})
        if req.method == "POST" and path == "/create_page/":
            p = {"id": self.next_id, "name": body["name"], "route": body["route"], "newLayoutSystem": True}
            self.next_id += 1
            self.cfg["pages"].append(p)
            return httpx.Response(200, json=p)
        if req.method == "DELETE" and path == "/page/":
            for p in self.cfg["pages"]:
                if p["id"] == body["id"]:
                    p["deleted_at"] = "now"
            return httpx.Response(200, json={})
        if req.method == "POST" and path == "/sheet_management/":
            tabs = [{"tab_id": i, "tab_name": n, "spreadsheet_id": body["spreadsheet_id"]}
                    for i, n in enumerate(["Calc", "Leads", "Old"])]
            return httpx.Response(200, json={"tabs": tabs})
        if req.method == "POST" and path == "/import_tabs/":
            new = [{"id": 500 + i, "tab_name": t["tab_name"], "spreadsheet_id": t["spreadsheet_id"],
                    "tab_id": t["tab_id"], "headers": ["frontly_id"]} for i, t in enumerate(body["tabs"])]
            self.cfg["spreadsheets"] += new
            return httpx.Response(200, json={"spreadsheets": new})
        if req.method == "POST" and path == "/app_settings/":
            self.cfg["app"].update(body)
            return httpx.Response(200, json={})
        return httpx.Response(404, json={"error": "not found"})

    def count(self, method, path):
        return sum(1 for m, p, _ in self.calls if m == method and p == path)


@pytest.fixture(autouse=True)
def _no_local_guard(monkeypatch):
    """The developer's .env may set an allowlist or read-only mode: tests must not depend on it."""
    monkeypatch.delenv("FRONTLY_ALLOWED_APPS", raising=False)
    monkeypatch.delenv("FRONTLY_READONLY", raising=False)


@pytest.fixture
def env(tmp_path, monkeypatch):
    monkeypatch.setattr(fclient, "BACKUP_DIR", tmp_path / "backups")
    srv = FakeServer()
    f = Frontly(token="test-token", transport=httpx.MockTransport(srv))
    return f, srv, tmp_path


def test_decrypt_roundtrip():
    assert decrypt(encrypt({"a": [1, "ñ"]})) == {"a": [1, "ñ"]}


def test_unauthorized_raises(tmp_path):
    f = Frontly(token="x", transport=httpx.MockTransport(lambda r: httpx.Response(401)))
    with pytest.raises(FrontlyError, match="401"):
        f.config(1)


def test_pages_skip_deleted_and_copy(env):
    f, srv, _ = env
    assert [p["id"] for p in f.pages(1)] == [100]
    p = f.page(1, 100)
    p["blocks"].clear()
    assert len(f.page(1, 100)["blocks"]) == 3  # cache not mutated


def test_config_cache_and_invalidation(env):
    f, srv, _ = env
    f.page(1, 100)
    f.data_sources(1)
    f.list_apps(1)
    assert srv.count("GET", "/config/") == 1
    f.update_app_settings(1, {"primary_color": "#fff"})
    assert f.config(1)["app"]["primary_color"] == "#fff"


def test_save_page_dry_run_does_not_write(env):
    f, srv, _ = env
    p = f.page(1, 100)
    r = f.save_page(1, p, dry_run=True)
    assert r["dry_run"] and srv.count("POST", "/page/") == 0


def test_save_page_writes_with_backup(env):
    f, srv, tmp = env
    p = f.page(1, 100)
    p["blocks"][1]["text"] = "changed"
    r = f.save_page(1, p)
    assert r["saved"] and srv.count("POST", "/page/") == 1
    assert (tmp / "backups" / "1").exists()
    assert f.page(1, 100)["blocks"][1]["text"] == "changed"


@pytest.mark.parametrize("mutate,msg", [
    (lambda p: p["blocks"].append({"id": 2, "componentId": "Text"}), "duplicate"),
    (lambda p: p["blocks"].append({"id": 9, "componentId": "Text", "layoutParent": 77}), "layoutParent=77"),
    (lambda p: p["blocks"].append({"id": 9, "componentId": "Table", "spreadsheet": 999}), "spreadsheet=999"),
    (lambda p: p["blocks"].append({"id": 9, "componentId": "Button", "clickAction": 5}), "clickAction=5"),
    (lambda p: p["blocks"].append({"id": 9, "componentId": "NotABlock"}), "componentId"),
    (lambda p: p["actions"][0]["steps"].append({"id": 2, "type": "NOTIFICATION", "parent": 9}), "parent=9"),
])
def test_validation_errors_block_save(env, mutate, msg):
    f, srv, _ = env
    p = f.page(1, 100)
    mutate(p)
    with pytest.raises(FrontlyError, match=msg):
        f.save_page(1, p, dry_run=True)
    assert srv.count("POST", "/page/") == 0


def test_validation_warns_on_unknown_field(env):
    f, _, _ = env
    errs, warns = f.validate_page({**f.page(1, 100), "blocks": [
        {"id": 1, "componentId": "Table", "spreadsheet": 10, "columnData": {"order": ["nope"]}}]}, 1)
    assert not errs and any("nope" in w for w in warns)


def test_add_update_remove_block(env):
    f, srv, _ = env
    r = f.add_block(1, 100, {"componentId": "Text", "text": "new"})
    assert r["block_id"] == 4
    b = next(b for b in f.page(1, 100)["blocks"] if b["id"] == 4)
    assert b["columnSpan"] == 4 and b["layoutParent"] is None
    f.update_block(1, 100, 4, {"text": "upd", "columnSpan": 2})
    b = next(b for b in f.page(1, 100)["blocks"] if b["id"] == 4)
    assert b["text"] == "upd" and b["columnSpan"] == 2
    r = f.remove_block(1, 100, 1)  # Row with child 2
    assert r["removed"] == [1, 2]
    assert [b["id"] for b in f.page(1, 100)["blocks"]] == [3, 4]


def test_update_missing_block(env):
    f, _, _ = env
    with pytest.raises(FrontlyError, match="99"):
        f.update_block(1, 100, 99, {"text": "x"})


def test_delete_page_guard(env):
    f, srv, _ = env
    with pytest.raises(FrontlyError, match="not created"):
        f.delete_page(1, 100)
    assert srv.count("DELETE", "/page/") == 0
    p = f.create_page(1, "agent-test", "agent-test")
    assert f.delete_page(1, p["id"])["deleted"]
    assert p["id"] not in [x["id"] for x in f.pages(1)]
    assert f.delete_page(1, 100, confirm_name="Home")["deleted"]


def test_theme_page_is_pure_and_idempotent():
    from frontly.themes import THEME_BLOCK_LABEL, theme_page
    page = make_config()["pages"][0]
    p1, s1 = theme_page(page, "modern-light")
    assert page["blocks"][-1]["componentId"] == "Table"  # input untouched
    tb = [b for b in p1["blocks"] if b.get("label") == THEME_BLOCK_LABEL]
    assert len(tb) == 1 and tb[0]["content"].startswith("<style>") and "\n" not in tb[0]["content"]
    assert "blockContainer" in next(b for b in p1["blocks"] if b["id"] == 3)["customCss"]
    p2, _ = theme_page(p1, "slate-pro")  # switching themes replaces theme CSS, keeps one theme block
    assert len([b for b in p2["blocks"] if b.get("label") == THEME_BLOCK_LABEL]) == 1
    assert "#0f766e" in next(b for b in p2["blocks"] if b["id"] == 3)["customCss"]["blockLabel"]


def test_theme_keeps_user_css_unless_overwrite():
    from frontly.themes import theme_page
    page = make_config()["pages"][0]
    page["blocks"][2]["customCss"] = {"blockContainer": "border: 3px solid red;"}
    p1, _ = theme_page(page, "modern-light")
    assert p1["blocks"][2]["customCss"]["blockContainer"] == "border: 3px solid red;"
    p2, _ = theme_page(page, "modern-light", overwrite=True)
    assert "14px" in p2["blocks"][2]["customCss"]["blockContainer"]


def test_shorthand_columns_hide_everything_else(env):
    from frontly.shorthand import expand_block
    f, _, _ = env
    b = expand_block({"id": 9, "componentId": "Table", "spreadsheet": 10,
                      "columns": ["name", {"key": "thickness", "label": "e [m]"}],
                      "filters": {"wall_id": 1}}, f.config(1))
    cd = b["columnData"]
    assert cd["order"] == ["name", "thickness"] and cd["config"]["thickness"]["label"] == "e [m]"
    assert cd["config"]["wall_id"]["active"] is False
    assert cd["config"]["wall_id__U"]["active"] is False  # relation column from data_relations
    assert "frontly_id" not in cd["config"]
    assert b["hiddenFilters"] == [{"key": "wall_id", "value": "1", "id": 1, "label": "wall_id"}]
    assert "columns" not in b and "filters" not in b


def test_save_page_expands_shorthands_and_reports_diff(env):
    f, srv, _ = env
    r = f.add_block(1, 100, {"componentId": "Table", "spreadsheet": 10, "columns": ["name"]})
    assert r["diff"]["blocks_added"] == [4]
    saved = next(b for b in srv.cfg["pages"][0]["blocks"] if b["id"] == 4)
    assert saved["columnData"]["config"]["thickness"]["active"] is False
    r = f.update_block(1, 100, 2, {"text": "x"}, dry_run=True)
    assert r["diff"]["blocks_changed"] == {2: ["text"]}


def test_table_order_without_hidden_columns_warns(env):
    f, _, _ = env
    page = f.page(1, 100)
    page["blocks"][2]["columnData"] = {"order": ["name"], "config": {}}
    _, warns = f.validate_page(page, 1)
    assert any("does not hide" in w for w in warns)


def test_backups_rollback_and_recreate(env):
    f, srv, _ = env
    f.update_block(1, 100, 2, {"text": "v2"})          # backup holds text "hi"
    bks = f.list_backups(1, page_id=100)
    assert bks and bks[0]["blocks"] == 3
    r = f.rollback_page(1, 100, bks[0]["name"], dry_run=True)
    assert r["diff"]["blocks_changed"] == {2: ["text"]}
    f.rollback_page(1, 100, bks[0]["name"])
    assert f.page(1, 100)["blocks"][1]["text"] == "hi"
    r = f.recreate_page(1, 100, bks[0]["name"], route="home-copy")
    new = f.page(1, r["new_page_id"])
    assert new["route"] == "home-copy" and len(new["blocks"]) == 3


def test_page_url(env):
    f, _, _ = env
    assert f.page_url(1, 100) == "https://test.frontly.ai/home"


def test_cli_dry_runs_do_not_write(env, monkeypatch, capsys):
    from frontly import cli
    f, srv, _ = env
    monkeypatch.setattr(cli, "Frontly", lambda: f)
    assert cli.main(["--app", "1", "block-update", "100", "2", '{"text": "cli"}']) == 0
    assert cli.main(["--app", "1", "page-delete", "100", "--confirm-name", "Home"]) == 0
    assert cli.main(["--app", "1", "app-settings", '{"primary_color": "#123"}']) == 0
    assert srv.count("POST", "/page/") == 0 and srv.count("DELETE", "/page/") == 0
    assert srv.count("POST", "/app_settings/") == 0
    assert cli.main(["--app", "1", "block-update", "100", "2", '{"text": "cli"}', "--yes"]) == 0
    assert srv.count("POST", "/page/") == 1


def test_compose_layout_rows_and_actions(env):
    from frontly.compose import compose
    f, _, _ = env
    blocks, actions = compose([
        {"componentId": "RichText", "content": "<h1>T</h1>"},
        {"row": [{"componentId": "Stat", "label": "A", "spreadsheet": 10, "metric": "Count"},
                 {"componentId": "Button", "text": "Go", "onClick": [{"notify": "hi"}, {"navigate": "home"}]}]},
        {"componentId": "Table", "spreadsheet": 10, "columns": ["name"], "onRecordClick": "default"},
    ], f.config(1))
    by = {b["id"]: b for b in blocks}
    assert [b["componentId"] for b in blocks] == ["RichText", "Row", "Stat", "Button", "Table"]
    assert by[3]["layoutParent"] == 2 and by[3]["fillRemainingSpace"] is True and by[2]["layoutParent"] is None
    assert by[4]["clickAction"] == 1 and by[5]["recordClickAction"] == "default"
    steps = actions[0]["steps"]
    assert [s["type"] for s in steps] == ["NOTIFICATION", "NAVIGATE"]
    assert steps[1]["parent"] == steps[0]["id"] and steps[1]["page"] == 100  # route resolved


def test_compose_page_saves_valid_page(env):
    f, srv, _ = env
    r = f.compose_page(1, 100, [{"row": [{"componentId": "Text", "text": "a"},
                                         {"componentId": "Button", "text": "b", "onClick": {"url": "https://x.y"}}]}],
                       theme="modern-light")
    assert r["saved"] and not r["warnings"]
    saved = srv.cfg["pages"][0]
    assert saved["actions"][0]["steps"][0]["destination"] == "url"
    assert any(b.get("label") == "__theme__" for b in saved["blocks"])


def test_compose_unknown_route_fails(env):
    from frontly.compose import ComposeError, compose
    f, _, _ = env
    with pytest.raises(ComposeError, match="nope"):
        compose([{"componentId": "Button", "onClick": {"navigate": "nope"}}], f.config(1))


def test_connect_google_sheet_dry_run_then_import_and_dedupe(env):
    f, srv, _ = env
    r = f.connect_google_sheet(1, "SHEET", ["Calc", "Leads"], dry_run=True)
    assert r["importing"] == ["Calc", "Leads"] and srv.count("POST", "/import_tabs/") == 0
    r = f.connect_google_sheet(1, "SHEET", ["Calc", "Leads"])
    assert [d["tab"] for d in r["data_sources"]] == ["Calc", "Leads"]
    r = f.connect_google_sheet(1, "SHEET")  # already imported tabs are skipped
    assert r["importing"] == ["Old"]


def test_generated_reference_is_up_to_date():
    import subprocess
    import sys
    from pathlib import Path

    root = Path(__file__).resolve().parent.parent
    r = subprocess.run([sys.executable, str(root / "tools/gen_reference.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


# ---------------------------------------------------------------- write guard, rows, field rules, apps as code
def _rows_server(srv):
    """Extend FakeServer with /google_sheets/ row calls on data source 10 (Layers)."""
    rows = [{"frontly_id": "1", "name": "brick", "thickness": "0.14", "wall_id": "1"}]
    orig = srv.__class__.__call__

    def handler(req):
        if req.url.path == "/google_sheets/":
            body = json.loads(req.content)
            srv.calls.append((req.method, req.url.path, body))
            m = body["method"]
            if m == "GET_ALL":
                return httpx.Response(200, json={"data": rows, "headers": ["frontly_id", "name", "thickness",
                                                                           "wall_id"]})
            if m == "GET_ROW":
                return httpx.Response(200, json={"data": next(r for r in rows if r["frontly_id"] == body["row_id"])})
            if m == "CREATE_ROW":
                assert isinstance(body["values"], list)  # list of {key, value}, as the editor sends it
                r = {"frontly_id": str(len(rows) + 1), **{kv["key"]: kv["value"] for kv in body["values"]}}
                rows.append(r)
                return httpx.Response(200, json=r)
            if m == "UPDATE_ROW":
                r = next(r for r in rows if r["frontly_id"] == body["row_id"])
                r.update({kv["key"]: kv["value"] for kv in body["values"]})
                return httpx.Response(200, json=r)
            if m == "DELETE_ROW":
                rows[:] = [r for r in rows if r["frontly_id"] != body["row_id"]]
                return httpx.Response(200, json={})
        return orig(srv, req)
    return handler, rows


def _env_with_rows(tmp_path, monkeypatch, **kw):
    monkeypatch.setattr(fclient, "BACKUP_DIR", tmp_path / "backups")
    srv = FakeServer()
    srv.cfg["spreadsheets"][0]["field_data"] = {"config": {"thickness": {"type": "float"},
                                                           "wall_id": {"type": "integer"}}}
    handler, rows = _rows_server(srv)
    return Frontly(token="test-token", transport=httpx.MockTransport(handler), **kw), srv, rows


def test_rows_crud_with_type_checks(tmp_path, monkeypatch):
    f, srv, rows = _env_with_rows(tmp_path, monkeypatch)
    assert f.list_rows(1, 10)["rows"][0]["name"] == "brick"
    bad = f.create_row(1, 10, {"name": "x", "thickness": "0,2", "wall_id": "1.5", "nope": 1})
    assert bad["refused"] and len(bad["errors"]) == 3 and len(rows) == 1
    assert f.create_row(1, 10, {"name": "wool", "thickness": "0.05"}, dry_run=True)["dry_run"] and len(rows) == 1
    f.create_row(1, 10, {"name": "wool", "thickness": "0.05", "wall_id": "1"})
    assert len(rows) == 2
    d = f.update_row(1, 10, "2", {"thickness": "0.08"}, dry_run=True)
    assert d["changes"] == {"thickness": {"from": "0.05", "to": "0.08"}} and rows[1]["thickness"] == "0.05"
    f.update_row(1, 10, "2", {"thickness": "0.08"})
    assert rows[1]["thickness"] == "0.08"
    assert f.delete_row(1, 10, "2", dry_run=True)["would_delete"]["name"] == "wool" and len(rows) == 2
    f.delete_row(1, 10, "2")
    assert len(rows) == 1


def test_write_guard_allowlist_and_read_only(tmp_path, monkeypatch):
    f, srv, rows = _env_with_rows(tmp_path, monkeypatch, allowed_apps={999})
    assert f.list_rows(1, 10)["rows"]  # reads are never limited
    with pytest.raises(FrontlyError, match="FRONTLY_ALLOWED_APPS"):
        f.create_row(1, 10, {"name": "x"})
    with pytest.raises(FrontlyError, match="FRONTLY_ALLOWED_APPS"):
        f.create_app("x", "x")
    f2, _, _ = _env_with_rows(tmp_path, monkeypatch, read_only=True)
    with pytest.raises(FrontlyError, match="read-only"):
        f2.create_page(1, "P", "p")
    assert f2.pages(1)


def test_rowtypes_dates_booleans_options_and_formulas():
    from frontly.rowtypes import check_values

    ds = {"title": "T", "headers": ["frontly_id", "Date", "Ok", "Status", "Phone", "Email"],
          "field_data": {"config": {"Date": {"type": "date"}, "Ok": {"componentId": "Switch"},
                                    "Status": {"componentId": "Select", "options": [{"value": "New"}]}}}}
    r = check_values(ds, {"Date": "2026-12-12", "Ok": "sí", "Status": "New", "Phone": "+56 9", "Email": "a@b"},
                     "DD/MM/YYYY")
    assert r["values"] == {"Date": "12/12/2026", "Ok": "TRUE", "Status": "New", "Phone": "'+56 9", "Email": "a@b"}
    assert not r["errors"] and len(r["warnings"]) == 2
    assert check_values(ds, {"Status": "Old", "Date": "tomorrow"})["errors"]


def test_field_rules_in_validation(env):
    f, srv, _ = env
    page = f.page(1, 100)
    page["blocks"].append({"id": 9, "componentId": "QuoteCalculator", "spreadsheet": 10,
                           "inputs": [{"label": "N", "cell": "C16", "isNumber": True, "minOffset": "x"},
                                      {"label": "Phone", "cell": "N16", "required": False, "customRegex": "^[0-9]+$"},
                                      {"label": "Name", "cell": "bad", "isAlphabetical": True},
                                      {"label": "Region", "cell": "C18", "componentId": "Select"}],
                           "results": [{"label": "Total", "cell": "N4"}]})
    errs, warns = f.validate_page(page, 1)
    text = " ".join(errs + warns)
    assert "minOffset" in text and "Select needs options" in text and "is not a cell" in text
    assert "rejects an empty value" in text and "accents" in text


def test_apps_as_code_pull_diff_push(env, tmp_path):
    from frontly import appcode

    f, srv, _ = env
    srv.cfg["app"]["openai_api_key"] = "sk-secret"
    r = appcode.pull(f, 1, tmp_path / "apps")
    root = tmp_path / "apps" / "test"
    assert r["pages"] == 1 and (root / "pages" / "home.json").exists()
    assert json.loads((root / "app.json").read_text())["openai_api_key"] == "<removed>"
    assert appcode.diff(f, 1, tmp_path / "apps")["changed"] == {}
    page = json.loads((root / "pages" / "home.json").read_text())
    page["blocks"][1]["text"] = "hello"
    (root / "pages" / "home.json").write_text(json.dumps(page))
    d = appcode.diff(f, 1, tmp_path / "apps")
    assert d["changed"]["home.json"]["blocks_changed"] == {2: ["text"]} or "home.json" in d["changed"]
    before = srv.count("POST", "/page/")
    assert appcode.push(f, 1, tmp_path / "apps")["would_push"] == ["home.json"]
    assert srv.count("POST", "/page/") == before
    appcode.push(f, 1, tmp_path / "apps", dry_run=False)
    assert srv.count("POST", "/page/") == before + 1
    assert appcode.diff(f, 1, tmp_path / "apps")["changed"] == {}


def test_public_page_warns_about_private_data_source(env):
    f, srv, _ = env
    page = f.page(1, 100)
    page["requireLogin"] = False
    page["blocks"].append({"id": 9, "componentId": "Table", "spreadsheet": 10})
    _, warns = f.validate_page(page, 1)
    assert any("signed-out visitors will see no data" in w for w in warns)
    srv.cfg["spreadsheets"][0]["allow_public_access"] = True
    f._invalidate(1)
    _, warns = f.validate_page(page, 1)
    assert not any("signed-out" in w for w in warns)


def test_shorthand_keeps_native_fields_and_columns():
    from frontly.shorthand import expand_block
    grid = {"componentId": "Grid", "spreadsheet": 10, "fields": [{"key": "name", "fontStyle": "headingMd"}]}
    kanban = {"componentId": "Kanban", "spreadsheet": 10, "columnKey": "status",
              "columns": [{"label": "To do", "value": "To do"}]}
    assert expand_block(grid, None)["fields"] == grid["fields"]
    assert "fieldData" not in expand_block(grid, None)
    assert expand_block(kanban, None)["columns"] == kanban["columns"]
    assert "columnData" in expand_block({"componentId": "Table", "columns": ["name"]}, None)


def test_set_navigation_writes_page_order(env):
    f, srv, _ = env
    srv.cfg["app"]["navigation"] = {"type": "header", "backgroundColor": "#123456",
                                    "pageOptions": [{"value": 100, "hidePage": False}]}
    f.create_page(1, "Secret", "secret")
    dry = f.set_navigation(1, order=["secret"], hidden=["secret"], dry_run=True)
    assert srv.count("POST", "/app_settings/") == 0
    nav = dry["navigation"]
    assert [o["value"] for o in nav["pageOrder"]] == [200, 100]
    assert nav["pageOrder"][0]["hidePage"] is True and nav["pageOrder"][1]["hidePage"] is False
    assert "pageOptions" not in nav and nav["backgroundColor"] == "#123456"
    f.set_navigation(1, order=["secret"], hidden=["secret"])
    f.set_navigation(1, order=["home"], nav_type="sidebar")
    saved = srv.cfg["app"]["navigation"]
    assert saved["type"] == "sidebar" and [o["value"] for o in saved["pageOrder"]] == [100, 200]
    assert saved["pageOrder"][1]["hidePage"] is True  # hidden=None keeps the previous flags
    with pytest.raises(FrontlyError):
        f.set_navigation(1, order=["nope"], dry_run=True)


def test_validator_modal_form_values_menu_rules():
    from frontly.validate import validate_page
    page = {"id": 1, "name": "x", "route": "x", "blocks": [
        {"id": 1, "componentId": "Menu", "items": [{"id": 1, "label": "a", "clickAction": 9}]},
        {"id": 2, "componentId": "TextButtonRow", "actions": [{"value": 8, "label": "b"}]}],
        "actions": [{"id": 1, "steps": [
            {"id": 1, "type": "MODAL", "action": "show"},
            {"id": 2, "type": "FORM_VALUES", "values": [], "parent": 1},
            {"id": 3, "type": "LOCAL_STATE", "values": [{"key": "n", "value": "{{ localState.n | increment 1 }}"}],
             "parent": 2}]}]}
    errs, warns = validate_page(page, {"spreadsheets": [], "pages": [], "custom_blocks": []})
    text = " ".join(errs + warns)
    assert "menu item" in text and "button value=8" in text and "set blockId" in text
    assert "FORM_VALUES needs blocks" in text and "increment.1" in text


# ---------------------------------------------------------------- users and access (Phase 11)
def _users_env(tmp_path, monkeypatch):
    monkeypatch.setattr(fclient, "BACKUP_DIR", tmp_path / "backups")
    srv = FakeServer()
    users = [{"id": 1, "email": "owner@example.com", "role": "owner", "user_groups": {}}]
    orig = srv.__class__.__call__

    def handler(req):
        body = json.loads(req.content) if req.content else None
        path = req.url.path
        if path.startswith("/admin_") or path == "/client_user_magic_link/":
            srv.calls.append((req.method, path, body))
        if path == "/admin_users_list/":
            return httpx.Response(200, json=users)
        if path == "/admin_create_user/":
            assert body["role"] == "user" and body["password"]
            u = {"id": 100 + len(users), **{k: v for k, v in body.items() if k != "password"}}
            users.append(u)
            return httpx.Response(200, json={"new_user": u})
        if path == "/admin_edit_user/":
            u = next(u for u in users if u["id"] == body["id"])
            u.update(body)
            return httpx.Response(200, json={})
        if path == "/admin_delete_user/":
            users[:] = [u for u in users if u["id"] != body["id"]]
            return httpx.Response(200, json={})
        if path == "/client_user_magic_link/":
            return httpx.Response(200, json={"link": f"https://test.frontly.ai?magic=secret{body['id']}"})
        if path == "/client_login/":
            assert "Authorization" not in req.headers and body["domain"] == "test.frontly.ai"
            ok = body["password"] == "pw-test"
            return httpx.Response(200, json={"token": "tok", "user": {}} if ok else
                                  {"error": "Invalid email or password", "code": 1})
        return orig(srv, req)
    return Frontly(token="test-token", transport=httpx.MockTransport(handler)), srv, users


def test_user_groups_page_access_and_fields(tmp_path, monkeypatch):
    f, srv, _ = _users_env(tmp_path, monkeypatch)
    dry = f.set_user_groups(1, [{"name": "Managers", "defaultPage": "home"}, {"name": "Team"}], dry_run=True)
    assert srv.count("POST", "/app_settings/") == 0
    assert [(g["id"], g.get("defaultPage")) for g in dry["user_groups"]] == [(1, 100), (2, None)]
    f.set_user_groups(1, [{"name": "Managers", "defaultPage": "home"}, {"name": "Team"}])
    # same names keep their ids; a left-out group is reported as removed
    r = f.set_user_groups(1, [{"name": "team", "defaultPage": None}, {"name": "Clients"}], dry_run=True)
    assert [g["id"] for g in r["user_groups"]] == [2, 3] and r["removed"] == ["Managers"]
    with pytest.raises(FrontlyError):
        f.set_page_access(1, "home", ["Nobody"], dry_run=True)
    res = f.set_page_access(1, "home", ["Managers"], require_login=True)
    page = next(p for p in srv.cfg["pages"] if p["id"] == 100)
    assert page["userGroups"] == [1] and page["requireLogin"] is True and res["saved"]
    f.set_page_access(1, 100, [])
    assert "userGroups" not in next(p for p in srv.cfg["pages"] if p["id"] == 100)
    with pytest.raises(FrontlyError):
        f.set_user_fields(1, [{"name": "email"}], dry_run=True)
    with pytest.raises(FrontlyError):
        f.set_user_fields(1, [{"name": "Team", "type": "Select"}], dry_run=True)
    f.set_user_fields(1, [{"name": "Team", "type": "Select", "options": [{"label": "A", "value": "A"}]}])
    assert srv.cfg["app"]["user_schema"][0]["id"] == 1


def test_users_create_update_delete_link(tmp_path, monkeypatch):
    f, srv, users = _users_env(tmp_path, monkeypatch)
    f.set_user_groups(1, [{"name": "Team"}])
    f.set_user_fields(1, [{"name": "Team role"}])
    assert f.create_user(1, "ana@example.com", "Ana", groups=["team"], dry_run=True)["would_create"][
        "user_groups"] == {"1": [1]}
    assert srv.count("POST", "/admin_create_user/") == 0
    with pytest.raises(FrontlyError):
        f.create_user(1, "ana@example.com", fields={"Unknown": 1})
    new = f.create_user(1, "ana@example.com", "Ana", groups=["Team"], fields={"Team role": "lead"})["created"]
    assert "password" not in new and new["Team role"] == "lead"
    assert f.list_users(1)[1]["groups"] == ["Team"]
    up = f.update_user(1, new["id"], groups=[], dry_run=True)
    assert up["changes"]["user_groups"]["to"] == {"1": []} and srv.count("POST", "/admin_edit_user/") == 0
    f.update_user(1, new["id"], last_name="Example")
    assert users[1]["last_name"] == "Example"
    assert "magic=" in f.user_login_link(1, new["id"])
    with pytest.raises(FrontlyError):
        f.user_login_link(1, 1)  # never for the owner
    with pytest.raises(FrontlyError):
        f.delete_user(1, 1, confirm_email="owner@example.com")  # never the owner
    other = Frontly(token="test-token", transport=f.http._transport)
    with pytest.raises(FrontlyError):
        other.delete_user(1, new["id"])  # not created in that session, no confirmation
    assert f.delete_user(1, new["id"], dry_run=True)["dry_run"]
    f.delete_user(1, new["id"])
    assert len(users) == 1


def test_signup_settings_and_group_validation(tmp_path, monkeypatch):
    f, srv, _ = _users_env(tmp_path, monkeypatch)
    srv.cfg["app"]["authentication"] = {"enableSignup": False, "loginHeader": "Hi"}
    f.set_user_groups(1, [{"name": "Team"}])
    with pytest.raises(FrontlyError):
        f.set_signup_settings(1, authentication={"nope": 1}, dry_run=True)
    r = f.set_signup_settings(1, authentication={"enableSignup": True}, default_group="Team",
                              signup_action=[{"type": "NAVIGATE", "destination": "page", "page": 100}])
    app = srv.cfg["app"]
    assert app["authentication"] == {"enableSignup": True, "loginHeader": "Hi"}
    assert app["default_user_group"] == 1 and app["user_signup_action"]["steps"][0]["id"] == 1 and r["saved"]
    page = {"id": 100, "name": "Home", "route": "home", "userGroups": [1, 9], "blocks": [
        {"id": 1, "componentId": "Text", "userGroupPermissions": [1]}], "actions": []}
    _, warns = f.validate_page(page, 1)
    text = " ".join(warns)
    assert "[9] are not user groups" in text and "stored key is userGroups" in text


def test_user_session_url_logs_in_with_test_password(tmp_path, monkeypatch):
    f, srv, _ = _users_env(tmp_path, monkeypatch)
    monkeypatch.setenv("FRONTLY_TEST_USER_PASSWORD", "pw-test")
    new = f.create_user(1, "omar@example.com", "Omar")["created"]
    assert next(c for c in srv.calls if c[1] == "/admin_create_user/")[2]["password"] == "pw-test"
    assert f.user_session_url(1, "omar@example.com") == "https://test.frontly.ai/?magic=tok"
    with pytest.raises(FrontlyError):
        f.user_session_url(1, new["id"], password="wrong")
    with pytest.raises(FrontlyError):
        f.user_session_url(1, 1)  # not the owner
    monkeypatch.delenv("FRONTLY_TEST_USER_PASSWORD")
    assert "magic=secret" in f.user_session_url(1, new["id"])  # falls back to the login link


# ---------------------------------------------------------------- display conditions and record permissions
def test_condition_shorthand_forms():
    from frontly.conditions import ConditionError, conditions
    assert conditions("{{ user.Team }} == Design") == [
        {"id": 1, "value1": "{{ user.Team }}", "operator": "equals", "value2": "Design", "conditionType": "and"}]
    c = conditions({"any": [["{{ params.id }}", "exists"], "{{ record.Status }} not in Done,Blocked",
                            {"left": "{{ user.Team }}", "op": "!=", "right": "Sales"}]})
    assert [(x["operator"], x["conditionType"]) for x in c] == [
        ("exists", "or"), ("not_in", "or"), ("does_not_equal", "or")]
    assert c[0]["value2"] == "" and c[1]["value2"] == "Done,Blocked"
    assert conditions(["{{ record.Due }}", "date in range", "2026-01-01|2026-12-31"])[0]["operator"] == \
        "date_in_range"
    assert conditions("{{ record.Hours }} > 3")[0]["operator"] == "greater_than"
    assert conditions("{{ record.a == b }} contains x")[0]["value1"] == "{{ record.a == b }}"
    with pytest.raises(ConditionError):
        conditions(["{{ a }}", "resembles", "b"])
    assert conditions(None) == []


def test_conditions_expand_on_blocks_fields_pages_steps():
    from frontly.shorthand import expand_page
    page = {"id": 1, "name": "x", "route": "x", "show_if": "{{ user.Team }} == Design", "blocks": [
        {"id": 1, "componentId": "Table", "spreadsheet": 10, "show_if": ["{{ params.view }}", "exists"],
         "permissions": {"create": False, "edit": "{{ user.Team }} == Design", "delete": False},
         "columns": [{"key": "name", "show_if": "{{ user.Team }} != Sales"}]},
        {"id": 2, "componentId": "Menu", "items": [{"label": "a", "show_if": "{{ user.id }} exists"}]}],
        "actions": [{"id": 1, "steps": [{"id": 1, "type": "NOTIFICATION", "run_if": "{{ form.ok }} is true"}]}]}
    p = expand_page(page, None)
    t, menu = p["blocks"]
    assert p["displayConditions"][0]["value2"] == "Design" and "show_if" not in p
    assert t["displayConditions"][0]["operator"] == "exists"
    assert t["showCreate"] is False and t["showDelete"] is False and t["showEdit"] is True
    assert t["editConditions"][0]["value1"] == "{{ user.Team }}" and "permissions" not in t
    assert t["columnData"]["config"]["name"]["conditions"][0]["operator"] == "does_not_equal"
    assert menu["items"][0]["conditions"][0]["operator"] == "exists"
    assert p["actions"][0]["steps"][0]["conditions"][0]["operator"] == "is_true"


def test_condition_validator_rules(env):
    f, srv, _ = env
    srv.cfg["spreadsheets"][0]["allow_public_access"] = True
    page = {"id": 100, "name": "Home", "route": "home", "newLayoutSystem": True, "blocks": [
        {"id": 1, "componentId": "Table", "spreadsheet": 10, "recordClickAction": "default",
         "displayConditions": [{"value1": "{{ user.a }}", "operator": "equals", "value2": "x",
                                "conditionType": "or"},
                               {"value1": "{{ user.b }}", "operator": "resembles", "value2": "y",
                                "conditionType": "and"}],
         "editConditions": [{"value1": "{{ record.Status }}", "operator": "does_not_equal", "value2": "Done"}]},
        {"id": 2, "componentId": "Text", "text": "t",
         "displayConditions": [{"value1": "{{ record.Due }}", "operator": "date_in_range", "value2": "2026"},
                               {"value1": "a", "operator": "equals", "value2": "b"}]}],
        "actions": [{"id": 1, "steps": [{"id": 1, "type": "NOTIFICATION",
                                         "conditions": [{"value1": "{{ x }}", "operator": "greater_than",
                                                         "value2": "many"}]}]}]}
    errs, warns = f.validate_page(page, 1)
    text = " ".join(errs + warns)
    assert "unknown operator 'resembles'" in text and "whole list as OR" in text
    assert "without the record" in text and "needs value2 'start|end'" in text
    assert "two fixed texts" in text and "is not a number" in text
    assert "anyone can delete records" in text  # edit has conditions, delete is left open
    page["blocks"][0]["showDelete"] = False
    _, warns = f.validate_page(page, 1)
    assert not any("anyone can" in w for w in warns)


# ---------------------------------------------------------------- relations and refresh fields
def test_set_relations_and_relation_column_rule(env):
    f, srv, _ = env
    srv.cfg["app"]["data_relations"] = []
    with pytest.raises(FrontlyError):
        f.set_relations(1, [{"parent": "Walls", "parent_column": "nope", "child": "Layers",
                             "child_column": "wall_id"}], dry_run=True)
    with pytest.raises(FrontlyError):
        f.set_relations(1, [{"parent": "Walls", "child": "Walls", "child_column": "wall"}], dry_run=True)
    dry = f.set_relations(1, [{"parent": "walls", "parent_column": "frontly_id", "child": 10,
                               "child_column": "wall_id", "display_column": "wall"}], dry_run=True)
    assert srv.count("POST", "/app_settings/") == 0
    assert "wall_id__U" in dry["relation_columns"]["10"]
    f.set_relations(1, [{"parent": "Walls", "parent_column": "frontly_id", "child": "Layers",
                         "child_column": "wall_id", "display_column": "wall"}])
    rel = srv.cfg["app"]["data_relations"][0]
    assert (rel["sheet1"], rel["sheet2"], rel["column2"], rel["display_column"], rel["id"]) == \
        (11, 10, "wall_id", "wall", 1)
    assert f.list_relations(1)[0]["parent"] == "Walls"
    page = {"id": 100, "name": "Home", "route": "home", "blocks": [
        {"id": 1, "componentId": "Table", "spreadsheet": 10,
         "columnData": {"order": ["name", "wall_id__U", "other__x"], "config": {}}}], "actions": []}
    _, warns = f.validate_page(page, 1)
    assert any("other__x need a data relation" in w for w in warns)
    assert not any("wall_id__U" in w and "relation" in w for w in warns)


def test_refresh_fields_dry_run_and_refresh(tmp_path, monkeypatch):
    f, srv, rows = _env_with_rows(tmp_path, monkeypatch)
    dry = f.refresh_fields(1, "Layers", dry_run=True)
    assert dry["added"] == [] and dry["removed"] == []
    srv.cfg["spreadsheets"][0]["headers"] = ["frontly_id", "name"]  # stored headers are stale
    dry = f.refresh_fields(1, 10, dry_run=True)
    assert dry["added"] == ["thickness", "wall_id"]
    r = f.refresh_fields(1, 10, disable_new_fields=True)
    body = [c for c in srv.calls if c[1] == "/google_sheets/"][-1][2]
    assert body["refresh_object"] == {"auto_detect_types": False, "disable_new_fields": True}
    assert r["refreshed"] == "Layers"


# ---------------------------------------------------------------- custom blocks
def _cb_env(tmp_path, monkeypatch):
    monkeypatch.setattr(fclient, "BACKUP_DIR", tmp_path / "backups")
    srv = FakeServer()
    srv.cfg["custom_blocks"] = []
    orig = srv.__class__.__call__

    def handler(req):
        body = json.loads(req.content) if req.content else None
        path = req.url.path
        if path.startswith("/custom_blocks/"):
            srv.calls.append((req.method, path, body))
            if req.method == "POST":
                cb = {"id": 900 + len(srv.cfg["custom_blocks"]), "original_id": None, **body["config"]}
                srv.cfg["custom_blocks"].append(cb)
                return httpx.Response(200, json=cb)
            cid = int(path.strip("/").split("/")[-1])
            if req.method == "PATCH":
                srv.cfg["custom_blocks"] = [body if c["id"] == cid else c for c in srv.cfg["custom_blocks"]]
            if req.method == "DELETE":
                srv.cfg["custom_blocks"] = [c for c in srv.cfg["custom_blocks"] if c["id"] != cid]
            return httpx.Response(200, json={})
        return orig(srv, req)
    return Frontly(token="test-token", transport=httpx.MockTransport(handler)), srv


def test_custom_blocks_create_place_modal_update_delete(tmp_path, monkeypatch):
    f, srv = _cb_env(tmp_path, monkeypatch)
    card = [{"column": [{"componentId": "Text", "text": "{{ record.name }}"}]}]
    with pytest.raises(FrontlyError):
        f.create_custom_block(1, "Bad", layout=card, kind="weird", dry_run=True)
    dry = f.create_custom_block(1, "Card", layout=card, kind="repeating", dry_run=True)
    assert dry["would_create"]["repeating"] is True and dry["would_create"]["blocks"][1]["layoutParent"] == 1
    assert srv.count("POST", "/custom_blocks/") == 0
    card_id = f.create_custom_block(1, "Card", layout=card, kind="repeating")["created"]["id"]
    help_id = f.create_custom_block(1, "Help", layout=[{"componentId": "Text", "text": "hi"}])["created"]["id"]
    with pytest.raises(FrontlyError):
        f.create_custom_block(1, "card", layout=card)  # name taken
    res = f.compose_page(1, 100, [
        {"componentId": "Button", "text": "Help", "onClick": {"modal": "help"}},
        {"custom_block": "Card", "spreadsheet": 10, "resultsPerPage": 5}])
    page = next(p for p in srv.cfg["pages"] if p["id"] == 100)
    custom = next(b for b in page["blocks"] if b["componentId"] == "Custom")
    assert custom["customBlock"] == card_id and res["saved"]
    assert page["actions"][0]["steps"][0] == {"type": "MODAL", "action": "show", "modalStyle": "modal",
                                              "label": "Help", "blockId": help_id, "id": 1, "parent": None}
    assert {c["name"]: c["used_on"] for c in f.list_custom_blocks(1)} == {"Card": ["home"], "Help": ["home"]}
    from frontly.compose import ComposeError
    with pytest.raises(ComposeError):
        f.compose_page(1, 100, [{"custom_block": "Help"}], dry_run=True)  # standard: not placeable
    errs, _ = f.validate_page({"id": 100, "name": "Home", "route": "home", "blocks": [
        {"id": 1, "componentId": "Custom", "customBlock": card_id},
        {"id": 2, "componentId": "Custom", "customBlock": 12345}], "actions": []}, 1)
    assert any("needs a spreadsheet" in e for e in errs) and any("12345" in e for e in errs)
    up = f.update_custom_block(1, "Card", name="Task card", dry_run=True)
    assert up["dry_run"] and srv.count("PATCH", f"/custom_blocks/{card_id}/") == 0
    f.update_custom_block(1, card_id, layout=[{"componentId": "Text", "text": "{{ record.wall }}"}])
    assert srv.cfg["custom_blocks"][0]["blocks"][0]["text"] == "{{ record.wall }}"
    with pytest.raises(FrontlyError):
        f.delete_custom_block(1, "Card")  # used on home
    f.compose_page(1, 100, [{"componentId": "Text", "text": "x"}])
    other = Frontly(token="test-token", transport=f.http._transport)
    with pytest.raises(FrontlyError):
        other.delete_custom_block(1, "Card")  # not created in that session
    f.delete_custom_block(1, "Card")
    assert [c["name"] for c in srv.cfg["custom_blocks"]] == ["Help"]


# ---------------------------------------------------------------- scaffold_crud
def test_on_record_click_steps_use_custom_record_click_action():
    from frontly.compose import compose
    from frontly.validate import validate_page
    blocks, actions = compose([{"componentId": "Table", "spreadsheet": 10,
                                "onRecordClick": {"navigate": 100, "params": {"id": "{{ record.frontly_id }}"}}},
                               {"componentId": "Grid", "spreadsheet": 10, "onRecordClick": "none"}], make_config())
    assert blocks[0]["recordClickAction"] == "action" and blocks[0]["customRecordClickAction"] == actions[0]["id"]
    assert blocks[1]["recordClickAction"] == "none" and "customRecordClickAction" not in blocks[1]
    errs, warns = validate_page({"id": 1, "name": "x", "route": "x", "blocks": [
        {"id": 1, "componentId": "Table", "spreadsheet": 10, "recordClickAction": 1}],
        "actions": [{"id": 1, "steps": []}]}, make_config())
    assert any("treats it as 'default'" in w for w in warns)


def test_scaffold_crud_dry_run_and_write(tmp_path, monkeypatch):
    monkeypatch.setattr(fclient, "BACKUP_DIR", tmp_path / "backups")
    srv = FakeServer()
    srv.cfg["app"]["user_groups"] = [{"id": 1, "name": "Managers"}]
    f = Frontly(token="test-token", transport=httpx.MockTransport(srv))
    with pytest.raises(FrontlyError):
        f.scaffold_crud(1, "Layers", columns=["name", "colour"], dry_run=True)  # unknown column
    with pytest.raises(FrontlyError):
        f.scaffold_crud(1, "Layers", fields=["name", "wall_id__wall"], dry_run=True)  # relation column in a form
    dry = f.scaffold_crud(1, "Layers", columns=["name", "wall_id__wall"], fields=["name", "thickness"],
                          allow={"delete": True}, groups=["Managers"], dry_run=True)
    assert set(dry["pages"]) == {"layers", "layers-detail", "layers-form"}
    assert all(not p["warnings"] for p in dry["pages"].values()), dry
    assert srv.count("POST", "/create_page/") == 0 and srv.count("POST", "/page/") == 0
    res = f.scaffold_crud(1, "Layers", columns=["name", "wall_id__wall"], fields=["name", "thickness"],
                          allow={"delete": True}, groups=["Managers"], theme=None)
    pages = {p["route"]: p for p in srv.cfg["pages"] if not p.get("deleted_at")}
    lst, det, frm = pages["layers"], pages["layers-detail"], pages["layers-form"]
    assert all(p["userGroups"] == [1] and p["requireLogin"] for p in (lst, det, frm))
    table = next(b for b in lst["blocks"] if b["componentId"] == "Table")
    assert table["recordClickAction"] == "action" and table["showEdit"] is False and table["showDelete"] is False
    nav = next(a for a in lst["actions"] if a["id"] == table["customRecordClickAction"])["steps"][0]
    assert nav["page"] == det["id"] and nav["urlParams"] == [{"key": "id", "value": "{{ record.frontly_id }}"}]
    forms = [b for b in frm["blocks"] if b["componentId"] == "Form"]
    assert [b["mode"] for b in forms] == ["create", "edit"] and forms[1]["rowId"] == "{{ params.id }}"
    assert [c["operator"] for b in forms for c in b["displayConditions"]] == ["does_not_exist", "exists"]
    steps = [s for a in det["actions"] for s in a["steps"]]
    assert any(s["type"] == "GOOGLE" and s["actionType"] == "delete" and s["rowId"] == "{{ params.id }}"
               for s in steps)
    hidden = {o["value"] for o in srv.cfg["app"]["navigation"]["pageOrder"] if o["hidePage"]}
    assert hidden == {det["id"], frm["id"]} and res["navigation"]["saved"]
    with pytest.raises(FrontlyError):
        f.scaffold_crud(1, "Layers", dry_run=True)  # routes taken
    again = f.scaffold_crud(1, "Layers", allow={"create": False, "edit": False}, update_existing=True,
                            dry_run=True)
    assert "layers-form" not in again["pages"] and all(p["exists"] for p in again["pages"].values())


def test_scaffold_crud_cards_view_creates_a_repeating_block(tmp_path, monkeypatch):
    f, srv = _cb_env(tmp_path, monkeypatch)
    dry = f.scaffold_crud(1, "Walls", view="cards", dry_run=True)
    assert dry["custom_block"] == "Walls card" and not srv.cfg["custom_blocks"]
    f.scaffold_crud(1, "Walls", view="cards", allow={"create": False, "edit": False}, theme=None)
    cb = srv.cfg["custom_blocks"][0]
    assert cb["name"] == "Walls card" and cb["repeating"] and cb["blocks"][1]["text"] == "{{ record.wall }}"
    lst = next(p for p in srv.cfg["pages"] if p["route"] == "walls")
    custom = next(b for b in lst["blocks"] if b["componentId"] == "Custom")
    assert custom["customBlock"] == cb["id"] and custom["spreadsheet"] == 11
    assert not any(p["route"] == "walls-form" for p in srv.cfg["pages"])


# ---------------------------------------------------------------- translations
def test_translations_list_and_set(tmp_path, monkeypatch):
    monkeypatch.setattr(fclient, "BACKUP_DIR", tmp_path / "backups")
    srv = FakeServer()
    srv.cfg["app"]["translations"] = {"logout": "Salir", "oldKey": "x"}
    f = Frontly(token="test-token", transport=httpx.MockTransport(srv))
    lst = f.list_translations(1, category="validation")
    assert {r["key"] for r in lst["translations"]} >= {"validationRequired", "validationInvalidEmail"}
    assert all(r["category"] == "Validation" for r in lst["translations"]) and lst["unknown_keys"] == {"oldKey": "x"}
    assert [r["key"] for r in f.list_translations(1, only_set=True)["translations"]] == ["logout"]
    with pytest.raises(FrontlyError):
        f.set_translations(1, {"pageTitle": "Hola"}, dry_run=True)
    dry = f.set_translations(1, {"searchText": "Buscar", "logout": ""}, dry_run=True)
    assert dry["changes"] == {"searchText": {"from": "", "to": "Buscar"}, "logout": {"from": "Salir", "to": ""}}
    assert srv.count("POST", "/app_settings/") == 0
    f.set_translations(1, {"searchText": "Buscar", "logout": ""})
    assert srv.calls[-1][2] == {"translations": {"oldKey": "x", "searchText": "Buscar"}}
    f.set_translations(1, {"validationRequired": "Obligatorio"}, replace=True)
    assert srv.cfg["app"]["translations"] == {"validationRequired": "Obligatorio"}
    assert f.set_translations(1, {"validationRequired": "Obligatorio"}) == {"dry_run": False, "changes": {}}
