"""Demo app used by the documentation: "Northwind Studio" client portal (fictional company and data).

App 35173 (frontly-mcp-demo.frontly.ai), Google Sheet "Frontly MCP Demo – Northwind Client Portal" with the tabs
Clients, Projects, Tasks, Requests, Quote (pricing formulas) and Quotes (saved quotes).
Pages: projects (dashboard), tasks, request (public form), quote (public quote calculator).

Quote tab, after import (Frontly inserted frontly_id as column A, so the sheet's B column became C):
C2 pages, C3 online store, C4 rush delivery -> C7 design, C8 development, C9 rush fee, C10 total (USD).

Usage: .venv/bin/python tools/pages/demo_portal.py [--yes]
"""
import json
import sys

from frontly import Frontly

A = 35173
CLIENTS, PROJECTS, TASKS, REQUESTS, QUOTE, QUOTES = 114983, 114984, 114985, 114986, 114987, 114988
PAGES = {"projects": "Projects", "tasks": "Tasks", "request": "Request a project", "quote": "Get a quote"}
SERVICES = ["Website", "Online store", "Mobile app", "Branding", "Other"]


def stat(label, ds, metric, field=None, **filters):
    b = {"componentId": "Stat", "label": label, "spreadsheet": ds, "valueType": "calculated", "metric": metric,
         "size": "extraSmall", "decimalPlaces": 0, "filters": filters}
    if field:
        b["field"] = field
    return b


LAYOUTS = {
    "projects": [
        {"componentId": "RichText", "content": "<h1>Projects</h1><p>All client projects of Northwind Studio, "
         "with status, dates and budget.</p>"},
        {"row": [stat("Active projects", PROJECTS, "Count", Status="In progress"),
                 stat("Planned", PROJECTS, "Count", Status="Planned"),
                 stat("Clients", CLIENTS, "Count"),
                 stat("Budget in progress (USD)", PROJECTS, "Sum", "Budget", Status="In progress")], "label": "KPIs"},
        {"row": [{"componentId": "Table", "label": "All projects", "spreadsheet": PROJECTS, "columnSpan": 3,
                  "showSearch": True, "showCreate": False, "resultsPerPage": 10, "onRecordClick": "default",
                  "permissions": {"edit": False, "delete": False},  # public page: read-only detail view
                  "columns": [{"key": "Code", "label": "Code"}, {"key": "Project", "label": "Project"},
                              {"key": "Client", "label": "Client"}, {"key": "Status", "label": "Status"},
                              {"key": "Due", "label": "Due"}, {"key": "Progress", "label": "Progress (%)"}]},
                 {"componentId": "Chart", "label": "Budget by client", "spreadsheet": PROJECTS,
                  "chartType": "PieChart", "variant": "Doughnut", "labelKey": "Client", "valueKey": "Budget",
                  "showLegend": True, "position": "below", "decimalPlaces": 0, "colorScheme": 5,
                  "onRecordClick": "none"}], "label": "Projects and budget"},
    ],
    "tasks": [
        {"componentId": "RichText", "content": "<h1>Tasks</h1><p>Open work across all projects.</p>"},
        {"row": [stat("To do", TASKS, "Count", Status="To do"), stat("In progress", TASKS, "Count",
                 Status="In progress"), stat("Blocked", TASKS, "Count", Status="Blocked"),
                 stat("Hours planned", TASKS, "Sum", "Hours")], "label": "KPIs"},
        {"componentId": "Table", "label": "Tasks", "spreadsheet": TASKS, "showSearch": True, "showCreate": False,
         "resultsPerPage": 20, "onRecordClick": "default", "permissions": {"edit": False, "delete": False},
         "columns": ["Task", "Project", {"key": "Project__Client", "label": "Client"}, "Owner", "Status", "Due",
                     "Hours"]},
    ],
    "request": [
        {"componentId": "RichText", "content": "<h1>Request a project</h1><p>Tell us what you need. We reply "
         "within two working days.</p>"},
        {"componentId": "Form", "label": "Project request", "spreadsheet": REQUESTS, "mode": "create",
         "gridLayout": True, "submitText": "Send request", "clearOnSubmit": True,
         "fields": [{"key": "Name", "label": "Your name", "required": True, "minOffset": "2", "maxOffset": "80"},
                    {"key": "Company", "label": "Company (optional)", "required": False, "maxOffset": "100"},
                    {"key": "Email", "label": "E-mail", "required": True, "isEmail": True},
                    {"key": "Service", "label": "Service", "required": True, "componentId": "Select",
                     "options": [{"label": s, "value": s} for s in SERVICES]},
                    {"key": "Budget", "label": "Budget (USD, optional)", "required": False,
                     "customRegex": "^$|^[1-9][0-9]*$", "customRegexError": "Enter a whole amount, e.g. 5000."},
                    {"key": "Message", "label": "Message", "required": False, "componentId": "TextArea",
                     "maxOffset": "1000"}]},
    ],
    "quote": [
        {"componentId": "RichText", "content": "<h1>Get a quote</h1><p>Price a website in seconds. The figure is "
         "an estimate; we confirm it after a short call.</p>"},
        {"componentId": "QuoteCalculator", "label": "Website quote", "hideHeader": True, "spreadsheet": QUOTE,
         "inputsLabel": "Your website", "resultsLabel": "Your quote (USD)", "buttonLabel": "Calculate my quote",
         "inputs": [
             {"label": "Number of pages", "section": "Your website", "cell": "C2", "componentId": "Input",
              "required": True, "isNumber": True, "customRegex": "^[1-9][0-9]*$",
              "customRegexError": "Enter a whole number above 0.", "maxOffset": "100", "defaultValue": "5"},
             {"label": "Online store", "section": "Your website", "cell": "C3", "componentId": "Switch",
              "required": False, "defaultValue": False},
             {"label": "Rush delivery (+20 %)", "section": "Your website", "cell": "C4", "componentId": "Switch",
              "required": False, "defaultValue": False},
             {"label": "Your name", "section": "Your contact details", "cell": "E2", "componentId": "Input",
              "required": True, "minOffset": "2", "maxOffset": "80"},
             {"label": "E-mail", "section": "Your contact details", "cell": "E3", "componentId": "Input",
              "required": True, "isEmail": True}],
         "results": [{"label": "Design", "cell": "C7"}, {"label": "Development", "cell": "C8"},
                     {"label": "Rush fee", "cell": "C9"}, {"label": "Total", "cell": "C10"}],
         "onSubmit": [{"type": "GOOGLE", "spreadsheet": QUOTES, "actionType": "create",
                       "formData": {"Date": "{{ time.now }}", "Name": "{{ inputs.E2 }}", "Email": "{{ inputs.E3 }}",
                                    "Pages": "{{ inputs.C2 }}", "Online store": "{{ inputs.C3 }}",
                                    "Rush delivery": "{{ inputs.C4 }}", "Total USD": "{{ results.C10 }}",
                                    "Status": "New"}},
                      {"notify": "Thanks! We saved your quote and will be in touch."}]},
    ],
}

if __name__ == "__main__":
    f = Frontly()
    dry = "--yes" not in sys.argv
    existing = {p.get("route"): p["id"] for p in f.pages(A)}
    for route, name in PAGES.items():
        if route not in existing:
            if dry:
                print(f"would create page {route}")
                continue
            existing[route] = f.create_page(A, name, route)["id"]
        r = f.compose_page(A, existing[route], LAYOUTS[route], theme="modern-light",
                           page_props={"requireLogin": False, "published": True}, dry_run=dry)
        print(route, json.dumps({"warnings": r.get("warnings"), "saved": r.get("saved", False)}))
