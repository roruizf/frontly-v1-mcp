"""Users and access on the demo app (Phase 11, item 1). Fictional people, @example.com addresses.

App 35173 (frontly-mcp-demo.frontly.ai), on top of tools/pages/demo_portal.py:

- custom user field ``Team`` (Select: Design, Development);
- user groups ``Team`` (default page my-tasks) and ``Managers`` (default page team-overview);
- page ``my-tasks`` (groups Team + Managers): the signed-in user's tasks, filtered by ``{{ user.first_name }}``
  against the Tasks ``Owner`` column, and a greeting with ``{{ user.Team }}``; a note shown only to the Design
  team (``show_if``); only the Design team can edit records, nobody can delete them (``permissions``; these conditions see the user,
  not the record);
- page ``team-overview`` (group Managers): every task, a "How we work" button that opens the standard custom block
  "Team guidelines" in a modal, and the repeating custom block "Task card" (one card per task, ``{{ record.x }}``);
- login page header "Sign in to the Northwind portal"; new sign-ups go to the Team group;
- translations of built-in texts (validation message, search, no results) into Spanish, as an example;
- pages ``clients``, ``clients-detail``, ``clients-form`` (group Managers): built with ``scaffold_crud``;
- test users: Omar Test (Team; owner of the task "Access review"), used by check_page --as-user; Sofia Demo and
  Lucas Demo (Team), Elena Ward (Managers), Nora Nogroup (no group: a signed-in user without groups sees every
  page). Users get FRONTLY_TEST_USER_PASSWORD when it is set (needed to sign in as them; the API cannot change a
  password later).

Usage: .venv/bin/python tools/pages/demo_users.py [--yes]
Check it: frontly --app 35173 check-page <page id> --as-user <user id> --expect ... --absent ...
"""
import json
import sys

from frontly import Frontly

A = 35173
TASKS = 114985
TEAMS = [{"label": "Design", "value": "Design"}, {"label": "Development", "value": "Development"}]
GROUPS = [{"name": "Team", "defaultPage": "my-tasks"}, {"name": "Managers", "defaultPage": "team-overview"}]
USERS = [("omar.test@example.com", "Omar", "Test", ["Team"], "Development"),
         ("sofia.demo@example.com", "Sofia", "Demo", ["Team"], "Design"),
         ("lucas.demo@example.com", "Lucas", "Demo", ["Team"], "Development"),
         ("elena.ward@example.com", "Elena", "Ward", ["Managers"], "Design"),
         ("nora.nogroup@example.com", "Nora", "Nogroup", [], "Development")]
TASK_COLUMNS = [{"key": "Task", "label": "Task"}, {"key": "Project", "label": "Project"},
                {"key": "Status", "label": "Status"}, {"key": "Due", "label": "Due"}]
CUSTOM_BLOCKS = {
    "Team guidelines": ("standard", "Content of the 'How we work' modal", [
        {"column": [
            {"componentId": "Text", "text": "How we work", "fontSize": 20, "fontWeight": 600},
            {"componentId": "Text", "text": "Update the status of your tasks every Friday. Move a task to Blocked "
             "as soon as you wait for someone, and say who in the task."},
        ]}]),
    "Task card": ("repeating", "One card per task (repeating custom block)", [
        {"column": [
            {"componentId": "Text", "text": "{{ record.Task }}", "fontSize": 16, "fontWeight": 600},
            {"componentId": "Text", "text": "{{ record.Owner }} · {{ record.Status }} · due {{ record.Due }}"},
        ]}]),
}
TRANSLATIONS = {"validationRequired": "Este campo es obligatorio.", "searchText": "Buscar",
                "noResultsMatch": "Ningún resultado coincide con la búsqueda"}
PAGES = {
    "my-tasks": ("My tasks", ["Team", "Managers"], [
        {"componentId": "RichText", "content": "<h1>My tasks</h1><p>Hello {{ user.first_name }} "
         "({{ user.Team || no team }}): these are the tasks assigned to you.</p>"},
        {"componentId": "RichText", "content": "<p><strong>Design team:</strong> check the style guide before "
         "you start a task.</p>", "show_if": "{{ user.Team }} == Design"},
        {"componentId": "Table", "label": "Assigned to me", "spreadsheet": TASKS, "showSearch": False,
         "showCreate": False, "resultsPerPage": 10, "onRecordClick": "default", "columns": TASK_COLUMNS,
         "filters": {"Owner": "{{ user.first_name }}"},
         "permissions": {"edit": "{{ user.Team }} == Design", "delete": False}},
    ]),
    "team-overview": ("Team overview", ["Managers"], [
        {"componentId": "RichText", "content": "<h1>Team overview</h1><p>Every task and who owns it "
         "(managers only).</p>"},
        {"componentId": "Button", "text": "How we work", "type": "basic", "onClick": {"modal": "Team guidelines"}},
        {"componentId": "Table", "label": "All tasks", "spreadsheet": TASKS, "showSearch": True,
         "showCreate": False, "resultsPerPage": 10, "onRecordClick": "none",
         "columns": TASK_COLUMNS + [{"key": "Owner", "label": "Owner"}]},
        {"custom_block": "Task card", "label": "Task cards", "spreadsheet": TASKS, "resultsPerPage": 6,
         "showSearch": False, "showCreate": False},
    ]),
}


def show(title, r):
    print(title, json.dumps(r, ensure_ascii=False, default=str)[:600])


if __name__ == "__main__":
    f = Frontly()
    dry = "--yes" not in sys.argv
    show("user fields", f.set_user_fields(A, [{"name": "Team", "type": "Select", "options": TEAMS,
                                                "editableByUser": False, "includeInSignup": False}], dry_run=dry))
    have_cb = {c["name"]: c for c in f.list_custom_blocks(A)}
    for name, (kind, desc, layout) in CUSTOM_BLOCKS.items():
        if name in have_cb:
            show(f"custom block {name}", f.update_custom_block(A, name, layout=layout, dry_run=dry))
        elif dry:
            print(f"would create custom block {name} ({kind})")
        else:
            show(f"custom block {name}", f.create_custom_block(A, name, layout=layout, kind=kind, description=desc))
    existing = {p.get("route"): p["id"] for p in f.pages(A)}
    for route, (name, _, _) in PAGES.items():
        if route not in existing:
            if dry:
                print(f"would create page {route}")
                continue
            existing[route] = f.create_page(A, name, route)["id"]
    if dry and (not all(r in existing for r in PAGES) or not all(n in have_cb for n in CUSTOM_BLOCKS)):
        print("(pages and groups need the pages and custom blocks first: run with --yes)")
        sys.exit(0)
    show("groups", f.set_user_groups(A, GROUPS, dry_run=dry))
    for route, (name, groups, layout) in PAGES.items():
        r = f.compose_page(A, existing[route], layout, theme="modern-light",
                           page_props={"requireLogin": True, "published": True}, dry_run=dry)
        show(f"page {route}", {"warnings": r.get("warnings"), "saved": r.get("saved", False)})
        if not dry:
            show(f"access {route}", {"saved": f.set_page_access(A, route, groups)["saved"]})
    show("sign-up", f.set_signup_settings(A, authentication={"loginHeader": "Sign in to the Northwind portal"},
                                          default_group="Team", dry_run=dry))
    have = {u.get("email"): u for u in f.list_users(A)}
    for email, first, last, groups, team in USERS:
        if email in have:
            r = f.update_user(A, have[email]["id"], groups=groups, fields={"Team": team}, dry_run=dry)
        else:
            r = f.create_user(A, email, first, last, groups=groups, fields={"Team": team}, dry_run=dry)
        show(f"user {email}", r)
    # CRUD pages for Clients, managers only (scaffold_crud); rebuilt from scratch on every run
    crud = f.scaffold_crud(A, "Clients", columns=["Client", "Contact", "City", "Since"],
                           fields=["Client", "Contact", "Email", "City", "Since"],
                           allow={"create": True, "edit": True, "delete": True}, groups=["Managers"],
                           update_existing=True, dry_run=dry)
    show("crud clients", {r: {"warnings": v["warnings"], "saved": v.get("saved", False)}
                          for r, v in crud["pages"].items()})
    show("translations", f.set_translations(A, TRANSLATIONS, dry_run=dry))
