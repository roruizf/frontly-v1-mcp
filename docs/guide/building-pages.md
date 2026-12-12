# Building pages

## The recommended flow

1. **Understand the app**: `get_app` (pages, data sources, styling).
2. **Understand the data**: `list_data_sources(sample_rows=3)`. Blocks use the **column keys** it returns.
   Relation columns appear as `<field>__<column>`.
3. **Learn the blocks you need**: `block_reference("Table")`, `block_reference("NAVIGATE")`…
4. **Work on a new page or a copy**: `create_page` or `duplicate_page`. Never edit an original you care about.
5. **Compose** the page with `compose_page` (below) and run it as a dry run.
6. **Fix** every error and read the warnings.
7. **Save**, apply a [theme](themes.md), take a **screenshot**, adjust.
8. **Test it like a visitor** with [check_page](testing.md): desktop and phone, signed out for public pages, and
   for forms an empty, a wrong and a good submission ([field rules](fields.md)).
9. **Small changes** later with `update_block`, `add_block`, `remove_block`.

## compose_page: describe the layout, not the JSON

`compose_page` takes a compact layout and generates block ids, `Row`/`Column` containers, layout links and actions.

```python
Frontly().compose_page(app_id, page_id, [
    {"componentId": "RichText", "content": "<h1>Projects</h1>"},
    {"row": [
        {"componentId": "Stat", "label": "Total", "spreadsheet": 1, "metric": "Count", "size": "extraSmall"},
        {"componentId": "Button", "text": "New project", "onClick": {"navigate": "new-project"}},
    ]},
    {"componentId": "Table", "spreadsheet": 1, "columns": ["name", "status"], "onRecordClick": "default"},
], theme="modern-light", dry_run=True)
```

| Item | Meaning |
|---|---|
| a block dict | one block (any `componentId` from the [catalog](../blocks/README.md)) |
| `{"row": [...]}` | blocks side by side; they share the width, and stay on one line |
| `{"column": [...]}` | blocks stacked inside a column (useful inside a row) |
| `{"custom_block": "<name or id>", ...}` | a reusable or repeating [custom block](#custom-blocks) |

**Actions.** `onClick`, `onRecordClick` and `onSubmit` take one step or a list of steps:

| Step | Does |
|---|---|
| `{"navigate": "route" \| "page name" \| page_id, "params": {...}}` | go to a page |
| `{"url": "https://…", "newWindow": true}` | open a link |
| `{"notify": "Saved", "error": false}` | show a message |
| `{"refresh": [block ids]}` | reload blocks |
| `{"logout": true}` | sign the user out |
| `{"modal": "<custom block name or id>"}` / `{"close_modal": true}` | open a standard custom block in a modal / close it |
| any full step with `"type"` | e.g. a `GOOGLE` row create or a `WEBHOOK` call ([action steps](../blocks/README.md)) |

Any step can add `"run_if"` ([conditions](conditions.md)).

## Block shorthands

`save_page`, `add_block` and `update_block` also accept these on any block:

```json
{"componentId": "Table", "spreadsheet": 93015,
 "columns": ["name", {"key": "thickness_m", "label": "Thickness [m]"}],
 "filters": {"construction_id": "1"}}
```

- `columns` (Table) and `fields` (Form, InfoList) show only the listed fields, in that order, and hide every other
  column, relation columns included.
- `filters` becomes the block's hidden filters.
- `show_if` and `permissions` set display conditions and record permissions
  ([Conditions and record permissions](conditions.md)).

## Custom blocks

A custom block is a group of blocks saved once and used in several places. Its kind is chosen at creation and
cannot change:

| Kind | Used as | Example on the demo (*Team overview*) |
|---|---|---|
| `standard` | the content of a modal (`{"modal": "<name>"}` step); the editor can also copy it into a page as a template | "Team guidelines", opened by the *How we work* button |
| `reusable` | a block on any page, `{"custom_block": "<name>"}`; editing it changes every page | – |
| `repeating` | a block drawn once per record of a data source; its texts use `{{ record.<column> }}` | "Task card": `{"custom_block": "Task card", "spreadsheet": <Tasks>, "resultsPerPage": 6}` |

```text
create_custom_block("Task card", kind="repeating", layout=[{"column": [
    {"componentId": "Text", "text": "{{ record.Task }}", "fontSize": 16, "fontWeight": 600},
    {"componentId": "Text", "text": "{{ record.Owner }} · {{ record.Status }} · due {{ record.Due }}"}]}])
```

The layout uses the same format as `compose_page`. `update_custom_block` replaces the content or renames it;
`list_custom_blocks` shows each block's kind and the pages that use it; `delete_custom_block` is refused while a
page uses it. Inputs of reusable blocks (`{{ input.x }}`) are not covered by the tools yet: set them in the editor.

## Layout rules learned the hard way

| Topic | What happens | Do this |
|---|---|---|
| Side-by-side blocks | `columnSpan` does not shrink a top-level block | put them in a `row` |
| KPI cards | `Stat` sizes `medium`/`large` grow huge with the card width | `size: "extraSmall"` |
| KPI rows | a row wraps to several lines | `compose` sets `flexWrap: false`; keep 3–5 cards |
| Table columns | listing an order alone does not hide columns | use the `columns` shorthand |
| Decimals | `decimalPlaces` also applies to counts | `0` for counts |
| Loading data | Google Sheets data can take 20–30 s on first load | wait before judging a screenshot |
| Restoring history | `restore_page_version` creates a **new** page | rename or delete the extra page afterwards |
| Custom JavaScript | blocked unless your Frontly organization allows it | don't rely on it |

## A whole CRUD in one call: scaffold_crud

`scaffold_crud` builds the list, detail and form pages of one data source, links them and adds the list to the
navigation:

```text
scaffold_crud("Clients", columns=["Client", "Contact", "City", "Since"],
              fields=["Client", "Contact", "Email", "City", "Since"],
              allow={"create": True, "edit": True, "delete": True}, groups=["Managers"])
```

| Page | Contents |
|---|---|
| `clients` | title, *New client* button, read-only Table; a click on a row opens the detail with `?id={{ record.frontly_id }}` |
| `clients-detail` | InfoList of the record `{{ params.id }}`; *Back*, *Edit*, *Delete* (a `GOOGLE` delete step, then back to the list) |
| `clients-form` | a create Form shown when there is no `id`, an edit Form (`rowId = {{ params.id }}`) when there is; both go back to the list |

Verified on the demo app as a *Managers* user, on desktop: create a client, open it, edit it, delete it (the sheet
ends as it started). A *Team* user does not get the pages, and a signed-out visitor is sent to `/login`.

- `allow` defaults to create and edit, no delete. Without create and edit there is no form page.
- `columns` may include relation columns (`Project__Client`); `fields` may not (they cannot be edited).
- `filters` adds hidden filters to the list, e.g. `{"Owner": "{{ user.first_name }}"}`
  ([Users and access](users.md)).
- `view="cards"` shows the list as a repeating custom block "*&lt;title&gt;* card" (first three columns). Cards have
  no click to the detail page yet.
- `groups` limits the three pages to those user groups (login required); without groups the pages need login
  unless `require_login=False` (CLI `--public`). Detail and form are hidden from the navigation.
- A route that already exists is refused; `update_existing=True` rebuilds those pages from scratch.
- Required columns (set in the data source's field settings) are required in the form too: fill them or the form
  shows "This field is required".
