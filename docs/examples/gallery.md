# Gallery: every block and action step

The demo app has one `gallery-*` page per area with a live example of each of the 34 block types and 25 action
steps, on the fictional Northwind Studio data. They are built by `tools/pages/gallery.py` and hidden from the
navigation bar with `set_navigation`. Their JSON is what the [block catalog](../blocks/README.md) shows as the real
example of each block and step.

| Page | Blocks and steps | Access |
|---|---|---|
| [gallery-content](https://frontly-mcp-demo.frontly.ai/gallery-content) | Text, RichText, Image, Video, Iframe, Icon, Button, Menu, TextButtonRow, Progress, Placeholder | public |
| [gallery-layout](https://frontly-mcp-demo.frontly.ai/gallery-layout) | Row, Column, Layout | public |
| [gallery-data](https://frontly-mcp-demo.frontly.ai/gallery-data) | Grid, Kanban, Calendar, Timeline, InfoList, Chart2, Map | public |
| [gallery-inputs](https://frontly-mcp-demo.frontly.ai/gallery-inputs) | Input, Select, TextArea, Switch; FORM_VALUES, FORM_VALIDATION | public |
| [gallery-actions](https://frontly-mcp-demo.frontly.ai/gallery-actions) | NOTIFICATION, NAVIGATE, LOCAL_STATE, LOGIC, COPY_TO_CLIPBOARD, SET_COOKIE, TIME_DELAY, SPINNER, JAVASCRIPT, REFRESH_BLOCKS, CSV_DOWNLOAD, GOOGLE (get), MODAL, CUSTOM_VARIABLE | public |
| gallery-ai | AIBlock, SmartBlock, Chatbot, Custom | sign-in |
| gallery-integrations | EMAIL, WEBHOOK, ZAPIER, MAKE, OPEN_AI, AI_GENERATE_RECORDS, WEB_SCRAPER, UPDATE_USER, GOOGLE (create), LOGOUT | sign-in |

Table, Stat, Chart, Form and QuoteCalculator are on the [client portal](client-portal.md) pages.

## What the gallery taught

- **Standalone inputs** are read with `{{ form.<key> }}`, not `{{ input.<key> }}`; `FORM_VALUES` needs
  `blocks: [<input block ids>]`.
- **`MODAL`** shows a *custom block* (`blockId`), not a block of the page. The script creates one with
  `POST /custom_blocks/`.
- **Step outputs** are `{{ step.<N> }}`: the row of a `GOOGLE get`, the `return` of a `JAVASCRIPT` step, the new
  list of a `LOGIC` step.
- **`TextButtonRow`** shows the label of the action it points to as the button text.
- **Menu** items point to page actions: `items: [{label, icon, clickAction: <action id>}]`.
- **`Grid` / `Kanban` / `Calendar` `fields`** and **`Kanban` `columns`** are real properties (card fields, board
  columns); the `fields` / `columns` shorthands now leave them alone.
- **Navigation:** the live app reads `navigation.pageOrder`; the editor panel calls it `pageOptions`.
- **CSV download** exports every column of the data source, not only the table's columns.
- **Chart2** draws one bar per row: `groupByField` was not applied. Use `Chart` for grouped charts.
- **Map** needs latitude/longitude columns, and on the demo it showed "This page didn't load Google Maps
  correctly".

## Rebuild

```bash
frontly --app 35173 backup
.venv/bin/python tools/pages/gallery.py            # dry run
.venv/bin/python tools/pages/gallery.py --yes      # or --only gallery-data,gallery-actions
frontly --app 35173 navigation --order projects,tasks,request,quote \
  --hidden gallery-content,gallery-layout,gallery-data,gallery-inputs,gallery-ai,gallery-actions,gallery-integrations --yes
```
