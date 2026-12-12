# Data and Google Sheets

Frontly V1 apps read and write **data sources**: Google Sheets tabs, Frontly DB tables, Supabase or Airtable.
Each tab becomes a data source with an id; blocks point to it with `spreadsheet: <id>`.

## Connect a Google Sheet

```text
connect_google_sheet(app_id, "<spreadsheet id from the URL>", ["Clients", "Leads"], dry_run=True)
```

The dry run lists the tabs Frontly sees and the ones it would import (tabs already connected are skipped). Run
it again with `dry_run=False` to import; the new data source ids come back in the answer.

> [!WARNING]
> **Frontly inserts a `frontly_id` column at column A of every imported tab.** Everything moves one column to the
> right. Sheet formulas adjust automatically, but any cell address you wrote down (for example for a quote
> calculator) changes: `B16` becomes `C16`. Read the sheet again after importing.

**Google access is per app.** An app can read sheets only if Google was connected to it. A new app gets that
connection only when it is created with `copy_data_integrations` from an app that already has Google connected
(`create_app(..., copy_data_integrations=True, from_app_id=<that app>)`). Otherwise the import fails with
*"No valid Google Sheets credentials"* and you have to connect Google in the editor.

The spreadsheet must be reachable by the Google account connected in Frontly.

## Reading and writing rows

| Need | How |
|---|---|
| Show a data source on a page without sign-in | `set_data_source_options(id, {"allow_public_access": true})`: without it, signed-out visitors see no data |
| Read, add, change or remove rows yourself | `list_rows`, `get_row`, `create_row`, `update_row`, `delete_row` (checked against the [column types](fields.md)) |
| Show rows | `Table`, `Grid`, `Kanban`, `Calendar`, `Chart`, `Stat`, `InfoList` blocks |
| Let users add or edit rows | `Form` block (`mode: "create"` or `"edit"`) or a `Table` with create/edit enabled |
| Write a row from a button or after a form | a `GOOGLE` action step (`actionType`: `get`, `create`, `edit`, `delete`) |
| Computed columns | formulas in the sheet (`ARRAYFORMULA` reaches new rows; plain formulas do not) |
| Run code | a Google Apps Script web app or an n8n flow, called with a `WEBHOOK` step |

Set the [column types](fields.md) after importing (whole numbers, decimals, dates, yes/no, option lists): forms,
filters and the row tools use them.

Values typed into a `GOOGLE` step are entered as if typed in the sheet: a phone number such as `+56 9…` becomes a
formula error. Prefix it with an apostrophe (`"'{{ form.phone }}"`) to store it as text.

## When the sheet's columns change

Add, rename or remove columns in the Google Sheet, then:

```text
refresh_fields("Tasks")                 # dry run: stored headers vs the sheet's
refresh_fields("Tasks", dry_run=False)  # the editor's "Refresh Fields"
```

Verified on the demo app: any read of the data source (a live page loading a table, the dry run) already makes
Frontly store the new headers; the refresh also gives new columns their field settings (text, `Input`) and drops
removed ones. `disable_new_fields=True` adds new columns switched off, so they do not appear in blocks until you
enable them. `auto_detect_types=True` (the editor's default) **overwrites** the column types you set with
`set_column_types`; the tool leaves it off.

## Relations between data sources

A relation links a **child** data source to a **parent**: a child row belongs to the parent row whose
`parent_column` equals the child's `child_column`.

```text
set_relations([{"parent": "Projects", "parent_column": "Code",
                "child": "Tasks", "child_column": "Project", "display_column": "Project"}])
```

The child then has **relation columns** `<child column>__<parent column>`: on the demo's public *Tasks* page the
table shows the client of each task's project with `{"key": "Project__Client", "label": "Client"}` (verified on
desktop and phone). The editor also offers them in cards and as `{{ record.Project__Client }}` (not checked live).
`display_column` is the parent column shown in forms instead of the raw value.

`set_relations` takes the **whole list** (left-out relations are removed; `list_relations` shows the current ones
and their columns). The validator warns when a block uses `x__y` columns without a matching relation. On the demo
both data sources are public; whether a public page can show relation columns from a private parent was not
checked.

## Quote calculators

The `QuoteCalculator` block turns a sheet into a calculator. Its **inputs** are cells (`C16`, `C18`…) and its
**results** are cells too. When a visitor presses the button, Frontly writes the inputs into the sheet, the
sheet's formulas recalculate, and the result cells come back. Your pricing logic stays in the sheet.

- Inputs can be text or number fields, selects, switches, checkboxes or dates, grouped in sections.
- After the result, `onSubmit` actions run with `{{ inputs.<cell> }}` and `{{ results.<cell> }}` available, for
  example to save a lead row and show a message.
- `run_quote(app_id, data_source_id, {"C16": 50}, ["N4"])` tests the sheet without the page.
- Every visitor writes into the same cells, so two quotes in the same second can mix. Fine for low traffic.

The [quote calculator example](../examples/quote-calculator.md) shows a full build.

## Calling n8n or other services

A `WEBHOOK` action step sends an HTTP request (method, URL, headers, body with `{{ }}` variables) and can wait for
the response. Use it to start an n8n workflow, send an e-mail or generate a PDF.
