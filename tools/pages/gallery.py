"""Gallery pages of the demo app: one live example of every block type and action step (fictional data).

App 35173 (frontly-mcp-demo.frontly.ai). Data sources: Clients, Projects, Tasks (public read access).
Pages (all published; the integrations page requires login so visitors cannot fire e-mails or webhooks):

- gallery-content       Text, RichText, Image, Video, Iframe, Icon, Button, Menu, Placeholder, TextButtonRow, Progress
- gallery-layout        Row, Column, Layout
- gallery-data          Grid, Kanban, Calendar, Timeline, Map, InfoList, Chart2 (Table, Stat, Chart are on /projects)
- gallery-inputs        Input, Select, TextArea, Switch (standalone) and the steps that read them
- gallery-ai            AIBlock, SmartBlock, Chatbot, Custom
- gallery-actions       client-side steps, safe to click: NOTIFICATION, NAVIGATE, LOCAL_STATE, LOGIC, COPY_TO_CLIPBOARD,
                        SET_COOKIE, TIME_DELAY, SPINNER, JAVASCRIPT, REFRESH_BLOCKS, CSV_DOWNLOAD, FORM_VALUES,
                        FORM_VALIDATION, MODAL, CUSTOM_VARIABLE, GOOGLE (get)
- gallery-integrations  server-side or account steps, configured but never clicked by the tests: EMAIL, WEBHOOK,
                        ZAPIER, MAKE, OPEN_AI, AI_GENERATE_RECORDS, WEB_SCRAPER, UPDATE_USER, GOOGLE (create), LOGOUT

Usage: .venv/bin/python tools/pages/gallery.py [--yes] [--only route,route]
"""
import json
import sys

from frontly import Frontly
from frontly.compose import _step, compose

A = 35173
CLIENTS, PROJECTS, TASKS = 114983, 114984, 114985
MODAL_BLOCK_NAME = "Gallery modal"  # custom block shown by the MODAL step (created by this script if missing)
EXAMPLE_IMG = "https://images.unsplash.com/photo-1497366216548-37526070297c?w=800"
EXAMPLE_VIDEO = "https://www.youtube.com/watch?v=aqz-KE-bpKQ"  # Big Buck Bunny (Blender Foundation, CC BY)


def h(title, text):
    return {"componentId": "RichText", "content": f"<h1>{title}</h1><p>{text}</p>"}


def kv(**pairs):
    return [{"id": i, "key": k, "value": v} for i, (k, v) in enumerate(pairs.items(), start=1)]


def btn(text, steps, **extra):
    return {"componentId": "Button", "text": text, "type": extra.pop("type", "secondary"), "onClick": steps, **extra}


def layouts(modal_block_id):
    return {
        "gallery-content": ("Gallery: content", False, [
            h("Content blocks", "One example of each content block. Fictional data."),
            {"row": [
                {"componentId": "Text", "label": "Text", "text": "Plain text block, **markdown** on.",
                 "isMarkdown": True, "fontSize": 16, "fontWeight": 400},
                {"componentId": "Icon", "label": "Icon", "icon": "FiStar", "size": 32, "color": "#2339D6",
                 "onClick": {"notify": "Icon clicked"}},
                {"componentId": "Button", "label": "Button", "text": "Primary button", "type": "primary",
                 "icon": "FiArrowRight", "onClick": {"notify": "Button clicked"}},
                {"componentId": "Menu", "label": "Menu", "icon": "FiMoreHorizontal", "items": [
                    {"id": 1, "label": "Say hello", "icon": "FiSmile", "clickAction": "__menu1"},
                    {"id": 2, "label": "Go to projects", "icon": "FiFolder", "clickAction": "__menu2"}]},
            ], "label": "Small blocks"},
            {"componentId": "TextButtonRow", "label": "TextButtonRow", "text": "Need a quote for your website?",
             "actions": [{"value": "__Get a quote", "label": "Get a quote"}]},
            {"row": [
                {"componentId": "Image", "label": "Image", "url": EXAMPLE_IMG, "height": 220, "objectFit": "cover",
                 "borderRadius": 8},
                {"componentId": "Video", "label": "Video", "url": EXAMPLE_VIDEO, "height": 220},
            ], "label": "Media"},
            {"componentId": "Iframe", "label": "Iframe", "url": "https://example.com", "height": 200},
            {"componentId": "Progress", "label": "Progress", "orientation": "responsive", "steps": [
                {"id": 1, "label": "Brief", "description": "Scope agreed"},
                {"id": 2, "label": "Design", "description": "Mock-ups"},
                {"id": 3, "label": "Build", "description": "Development"},
                {"id": 4, "label": "Launch", "description": "Go live"}]},
            {"componentId": "Placeholder", "label": "Placeholder", "height": 40},
        ]),
        "gallery-layout": ("Gallery: layout", False, [
            h("Layout blocks", "Row, Column and Layout containers."),
            {"row": [
                {"column": [{"componentId": "Text", "text": "Column A, item 1"},
                            {"componentId": "Text", "text": "Column A, item 2"}],
                 "label": "Column A", "gap": 10, "backgroundColor": "#F3F5FF"},
                {"column": [{"componentId": "Text", "text": "Column B, item 1"},
                            {"componentId": "Text", "text": "Column B, item 2"}],
                 "label": "Column B", "gap": 10, "backgroundColor": "#FFF7E6"},
            ], "label": "Row with two columns", "gap": 20},
            {"componentId": "Layout", "label": "Layout", "layout": 8},
        ]),
        "gallery-data": ("Gallery: data", False, [
            h("Data blocks", "Projects, tasks and clients of the fictional Northwind Studio."),
            {"componentId": "Grid", "label": "Grid", "spreadsheet": PROJECTS, "showCreate": False,
             "recordClickAction": "none", "gridMode": "dynamic", "cardWidth": "250px", "resultsPerPage": 6,
             "badge": "Status", "fields": [{"id": 1, "key": "Project", "fontStyle": "headingMd"},
                                           {"id": 2, "key": "Client", "fontStyle": "bodyMd", "label": "Client"},
                                           {"id": 3, "key": "Due", "fontStyle": "bodySm", "label": "Due"}]},
            {"componentId": "Kanban", "label": "Kanban", "spreadsheet": TASKS, "showCreate": False,
             "recordClickAction": "none", "columnKey": "Status",
             "columns": [{"id": 1, "label": "To do", "value": "To do"},
                         {"id": 2, "label": "In progress", "value": "In progress"},
                         {"id": 3, "label": "Blocked", "value": "Blocked"},
                         {"id": 4, "label": "Done", "value": "Done"}],
             "fields": [{"id": 1, "key": "Task", "fontStyle": "headingSm"},
                        {"id": 2, "key": "Owner", "fontStyle": "bodySm"}]},
            {"componentId": "Calendar", "label": "Calendar", "spreadsheet": PROJECTS, "showCreate": False,
             "recordClickAction": "none", "eventLabel": "Project", "startDate": "Start", "endDate": "Due",
             "weekStart": "monday", "isPreventPastEvents": False},
            {"row": [
                {"componentId": "Timeline", "label": "Timeline", "spreadsheet": PROJECTS, "leftContent": "Start",
                 "rightContent": "Project", "sortingColumn": "Start", "sortingDirection": "asc",
                 "permissions": {"edit": False, "delete": False}},
                {"componentId": "InfoList", "label": "InfoList (project 2)", "spreadsheet": PROJECTS, "rowId": "2",
                 "fields": ["Code", "Project", "Client", "Status", "Budget"]},
            ], "label": "Timeline and detail"},
            {"row": [
                {"componentId": "Chart2", "label": "Chart2 (budget by status)", "spreadsheet": PROJECTS,
                 "chartType": "bar", "labelField": "Status", "valueField": "Budget", "groupByField": "Status",
                 "groupByMetric": "sum",
                 "recordClickAction": "none"},
                {"componentId": "Map", "label": "Map (needs latitude/longitude columns)", "spreadsheet": CLIENTS,
                 "showCreate": False, "recordClickAction": "none", "height": 300},
            ], "label": "Chart2 and map"},
        ]),
        "gallery-inputs": ("Gallery: inputs", False, [
            h("Standalone inputs", "Inputs outside a form. Their values are read as form.key inside double braces."),
            {"row": [
                {"componentId": "Input", "label": "Input", "key": "city", "placeholder": "City", "id": 50},
                {"componentId": "Select", "label": "Select", "key": "service", "id": 51, "selectText": "Choose a service",
                 "options": [{"label": s, "value": s} for s in ("Website", "Online store", "Branding")]},
                {"componentId": "Switch", "label": "Switch", "key": "urgent", "id": 52},
            ], "label": "Inputs"},
            {"componentId": "TextArea", "label": "TextArea", "key": "notes", "placeholder": "Notes"},
            {"row": [
                btn("Show input values", {"notify": "{{ form.city }} / {{ form.service }} / {{ form.urgent }} / {{ form.notes }}"},
                    type="primary"),
                btn("Set input values (FORM_VALUES)", {"type": "FORM_VALUES", "blocks": [50], "values": kv(city="Valparaiso")}),
                btn("Validate (FORM_VALIDATION)", {"type": "FORM_VALIDATION", "showFieldErrors": True}),
            ], "label": "Input actions"},
        ]),
        "gallery-ai": ("Gallery: AI", True, [
            h("AI blocks", "Need the app's AI settings; configured here for reference."),
            {"componentId": "AIBlock", "label": "AIBlock: ask about projects", "spreadsheet": PROJECTS,
             "submitButtonText": "Ask", "maxCharacters": 2000},
            {"componentId": "SmartBlock", "label": "SmartBlock: ask about tasks", "spreadsheet": TASKS,
             "submitButtonText": "Ask"},
            {"componentId": "Chatbot", "label": "Chatbot", "assistantName": "Northwind assistant",
             "systemPrompt": "You answer questions about Northwind Studio's services. Fictional company.",
             "initialMessage": "Hi! Ask me about our services."},
            {"componentId": "Custom", "label": "Custom"},
        ]),
        "gallery-actions": ("Gallery: actions", False, [
            h("Client-side action steps", "Each button runs one step type. Safe to click."),
            {"componentId": "Text", "label": "Local state", "text": "Local state: {{ localState.counter || 0 }} · "
             "list: {{ localState.list }} · cookie: {{ cookies.gallery_demo }}", "fontSize": 16},
            {"row": [
                btn("NOTIFICATION", {"notify": "Hello from a NOTIFICATION step"}),
                btn("NAVIGATE (page + params)", {"navigate": "projects", "params": {"from": "gallery"}}),
                btn("NAVIGATE (url, new window)", {"url": "https://example.com", "newWindow": True}),
                btn("LOCAL_STATE +1", {"type": "LOCAL_STATE",
                                       "values": kv(counter="{{ localState.counter.increment.1 }}")}),
            ], "label": "Row 1", "flexWrap": True},
            {"row": [
                btn("LOGIC (add to list)", [
                    {"type": "LOGIC", "operation": "addToCommaSeparatedString", "list": "{{ localState.list }}",
                     "value": "item", "uniqueValues": False},
                    {"type": "LOCAL_STATE", "values": kv(list="{{ step.1 }}")}]),
                btn("COPY_TO_CLIPBOARD", [{"type": "COPY_TO_CLIPBOARD", "value": "Copied from the gallery"},
                                          {"notify": "Copied"}]),
                btn("SET_COOKIE", [{"type": "SET_COOKIE", "key": "gallery_demo", "value": "set",
                                    "expiryTime": "1"}, {"notify": "Cookie set"}]),
                btn("TIME_DELAY + SPINNER", [{"type": "SPINNER", "action": "show", "text": "Waiting 2 s"},
                                             {"type": "TIME_DELAY", "seconds": 2},
                                             {"type": "SPINNER", "action": "hide"},
                                             {"notify": "Done waiting"}]),
            ], "label": "Row 2", "flexWrap": True},
            {"row": [
                btn("JAVASCRIPT", [{"type": "JAVASCRIPT", "javascript": "return 6 * 7;"}, {"notify": "JS returned {{ step.1 }}"}]),
                btn("REFRESH_BLOCKS", [{"type": "REFRESH_BLOCKS", "blocks": ["__table"]}, {"notify": "Refreshed"}]),
                btn("CSV_DOWNLOAD", {"type": "CSV_DOWNLOAD", "block": "__table", "fileName": "clients"}),
                btn("GOOGLE get row 1", [{"type": "GOOGLE", "spreadsheet": CLIENTS, "actionType": "get",
                                          "rowId": "1", "disableSuccessNotification": True},
                                         {"notify": "Row 1: {{ step.1.Client }}"}]),
                btn("MODAL (custom block)", {"type": "MODAL", "action": "show", "modalStyle": "modal",
                                             "label": "Gallery modal", "blockId": modal_block_id}),
                btn("CUSTOM_VARIABLE", {"type": "CUSTOM_VARIABLE", "variables": []}),
            ], "label": "Row 3", "flexWrap": True},
            {"componentId": "Table", "label": "Clients", "spreadsheet": CLIENTS, "showCreate": False,
             "recordClickAction": "none", "resultsPerPage": 5, "columns": ["Client", "City", "Since"],
             "id": 900},
        ]),
        "gallery-integrations": ("Gallery: integrations", True, [
            h("Server-side and account steps", "Configured for reference. Not clicked by the tests: they send "
              "e-mails, call external services or change the signed-in user."),
            {"row": [
                btn("EMAIL", {"type": "EMAIL", "recipientEmails": "{{ user.email }}", "senderName": "Northwind",
                              "subject": "Gallery test", "body": "<p>Hello {{ user.first_name }}</p>"}),
                btn("WEBHOOK", {"type": "WEBHOOK", "method": "POST", "runLocation": "backEnd",
                                "url": "https://example.com/hook", "headers": kv(**{"X-Demo": "1"}),
                                "body": kv(project="P-101"), "waitForResponse": True}),
                btn("ZAPIER", {"type": "ZAPIER", "webhookUrl": "https://hooks.zapier.com/hooks/catch/0/demo",
                               "values": kv(project="P-101")}),
                btn("MAKE", {"type": "MAKE", "scenario": None, "values": kv(project="P-101")}),
            ], "label": "Integrations", "flexWrap": True},
            {"row": [
                btn("OPEN_AI", [{"type": "OPEN_AI", "prompt": "Write a one-line tagline for a web studio.",
                                 "responseType": "text"}, {"notify": "{{ step.1.response }}"}]),
                btn("AI_GENERATE_RECORDS", {"type": "AI_GENERATE_RECORDS", "dataSource": TASKS,
                                            "prompt": "Three tasks for a website launch", "aiResponseView": True}),
                btn("WEB_SCRAPER", [{"type": "WEB_SCRAPER", "url": "https://example.com"},
                                    {"notify": "{{ step.1 }}"}]),
            ], "label": "AI", "flexWrap": True},
            {"row": [
                btn("UPDATE_USER", {"type": "UPDATE_USER", "values": kv(first_name="Demo")}),
                btn("GOOGLE create task", {"type": "GOOGLE", "spreadsheet": TASKS, "actionType": "create",
                                           "formData": {"Task": "Gallery test task", "Status": "To do"}}),
                btn("LOGOUT", {"logout": True}),
            ], "label": "User and data", "flexWrap": True},
        ]),
    }


def _patch_refs(blocks, actions, ref_actions):
    """Resolve "__name" placeholders: menu items and TextButtonRow buttons point to page actions by id."""
    for b in blocks:
        for it in b.get("items") or []:
            if isinstance(it.get("clickAction"), str) and it["clickAction"].startswith("__"):
                it["clickAction"] = ref_actions[it["clickAction"]]
        for it in b.get("actions") or []:
            if isinstance(it.get("value"), str) and it["value"].startswith("__"):
                it["value"] = ref_actions[it["value"]]
    for a in actions:
        for st in a.get("steps", []):
            if st.get("blocks") == ["__table"]:
                st["blocks"] = [900]
            if st.get("block") == "__table":
                st["block"] = 900


def modal_block(f, dry):
    cfg = f.config(A, fresh=True)
    for cb in cfg.get("custom_blocks") or []:
        if cb.get("name") == MODAL_BLOCK_NAME:
            return cb["id"]
    if dry:
        print("would create custom block", MODAL_BLOCK_NAME)
        return None
    body = {"config": {"name": MODAL_BLOCK_NAME, "description": "Content of the gallery MODAL step",
                       "reusable": False, "repeating": False,
                       "blocks": [{"id": 1, "componentId": "Column", "layoutParent": None},
                                  {"id": 2, "componentId": "Text", "layoutParent": 1,
                                   "text": "This modal is a custom block."}],
                       "actions": []}}
    r = f.request("POST", "/custom_blocks/", app_id=A, json_body=body)
    f._invalidate(A)
    print("created custom block", json.dumps(r)[:300])
    return (r or {}).get("id")


if __name__ == "__main__":
    f = Frontly()
    dry = "--yes" not in sys.argv
    only = None
    if "--only" in sys.argv:
        only = set(sys.argv[sys.argv.index("--only") + 1].split(","))
    mid = modal_block(f, dry)
    existing = {p.get("route"): p["id"] for p in f.pages(A, fresh=True)}
    for route, (name, login, layout) in layouts(mid).items():
        if only and route not in only:
            continue
        ref_actions = {}
        extra_actions = []
        if route == "gallery-content":
            extra_actions = [("__menu1", {"notify": "Hello from the menu"}), ("__menu2", {"navigate": "projects"}),
                             ("Get a quote", {"navigate": "quote"})]
        if route not in existing:
            if dry:
                print(f"would create page {route}")
                continue
            existing[route] = f.create_page(A, name, route)["id"]
        cfg = f.config(A)
        blocks, actions = compose(layout, cfg)
        nxt = max([a["id"] for a in actions] or [0]) + 1
        for ref, step in extra_actions:
            aid, nxt = nxt, nxt + 1
            st = _step(step, cfg)
            st.update({"id": 1, "parent": None})
            # TextButtonRow shows the action's label as the button text
            actions.append({"id": aid, "label": ref.strip("_"), "steps": [st]})
            ref_actions[ref if ref.startswith("__") else "__" + ref] = aid
        _patch_refs(blocks, actions, ref_actions)
        page = f.page(A, existing[route])
        page.update({"blocks": blocks, "actions": actions, "newLayoutSystem": True, "published": True,
                     "requireLogin": login})
        page.setdefault("customCss", {"root": "padding: 30px; display: flex; flex-direction: column; gap: 24px;"})
        r = f.save_page(A, page, dry_run=dry)
        print(route, json.dumps({"errors": r.get("errors"), "warnings": r.get("warnings"),
                                 "saved": r.get("saved", False)})[:1500])
