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

**Actions.** `onClick`, `onRecordClick` and `onSubmit` take one step or a list of steps:

| Step | Does |
|---|---|
| `{"navigate": "route" \| "page name" \| page_id, "params": {...}}` | go to a page |
| `{"url": "https://…", "newWindow": true}` | open a link |
| `{"notify": "Saved", "error": false}` | show a message |
| `{"refresh": [block ids]}` | reload blocks |
| `{"logout": true}` | sign the user out |
| any full step with `"type"` | e.g. a `GOOGLE` row create or a `WEBHOOK` call ([action steps](../blocks/README.md)) |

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
