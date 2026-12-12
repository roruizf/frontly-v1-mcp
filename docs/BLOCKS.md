# Page and block format (Frontly V1)

Guide for an agent to generate valid pages. Real pages: `../examples/frontly-mcp-demo/pages/`.

**Full catalog** (editor props with defaults, options, conditions and real examples): `docs/blocks/README.md`,
MCP tool `block_reference("Table")` or `frontly block-ref Table`. Regenerate with
`node tools/extract_blocks.js research/frontly-v1-editor-main.*.js > docs/blocks/catalog.json && .venv/bin/python tools/gen_block_docs.py`.

## Page

```json
{
  "id": 100858,                 // assigned by /create_page/
  "name": "Proyectos",
  "route": "proyectos",         // URL: /proyectos
  "published": true,
  "requireLogin": true,
  "deleted_at": null,
  "icon": "BsSpeedometer2",     // navigation icon (react-icons: Bs*, Fi*...)
  "newLayoutSystem": true,      // ALWAYS USE on new pages
  "customCss": { "root": "padding: 30px; display: flex; flex-direction: column; gap: 30px;" },
  "blocks": [ ... ],
  "actions": [ ... ]
}
```

`POST /page/` replaces the full page: always start from the current JSON (`get_page`) and modify it.

## Two layout systems

1. **New (`newLayoutSystem: true`)** — recommended. Blocks flow; each block uses
   `columnSpan` (1–4, width in a 4-column grid) and `rowSpan`. `Row` / `Column` containers
   and child blocks with `layoutParent: <container id>`. See `examples/frontly-mcp-demo/pages/projects.json`.
2. **Old** (`layoutType: "default"`) — absolute positions in `gridPosition.{desktop,tablet,mobile}
   .{top,left,width,height}`. Do not use on new pages.

## Common block properties

| Property | Use |
|---|---|
| `id` | unique integer **within the page** |
| `componentId` | block type (list below) |
| `label` | visible title |
| `spreadsheet` | data source id (`list_data_sources`) |
| `columnSpan`, `rowSpan` | size (new layout) |
| `layoutParent` | id of the containing `Row`/`Column`, or `null` |
| `backgroundColor` | block color |
| `fieldData` / `columnData` | `{order:[fields...], config:{field:{active, label, type, componentId, isNumber...}}}` |
| `displayConditions`, `hiddenFilters` | visibility and filters |
| `clickAction` / `recordClickAction` | id of an action in `page.actions`, or `"default"` |
| `userGroups` | user group ids that may see the block (also on the page); none = everyone ([Users and access](guide/users.md)) |

## Block types (componentId)

Data: `Table`, `DataGrid`, `Grid` (cards), `Kanban`, `Calendar`, `Timeline`, `Map`, `InfoList`
(single-record detail), `Stat`, `Chart`, `Progress`.
Forms: `Form`, `MultiForm`, `QuoteCalculator`.
Content: `Text`, `RichText` (HTML in `content`), `Image`, `Video`, `Iframe`, `Icon`, `Button`,
`Menu`, `Placeholder`.
Layout: `Row`, `Column`, `Layout`.
AI / other: `AIBlock`, `Chatbot`, `SmartBlock`, `Custom`, `CustomBlock`.
Form fields (inside `fieldData.config.*.componentId`): `Input`, `TextArea`, `Select`,
`MultiSelect`, `Autocomplete`, `Checkbox`, `Switch`, `ImageUpload`, `ColorPicker`, `Tags`.

To see how a specific type is configured use `block_reference("Kanban")` (catalog) or `block_examples("Kanban")` (live).
If a type has no examples, create it once in the editor, save and read it with `get_page`.

## Minimal examples (new layout)

```json
{"id":1,"componentId":"Table","label":"Usuarios","spreadsheet":93010,"columnSpan":4,"rowSpan":1,
 "showSearch":true,"showCreate":true,"resultsPerPage":25,"rowHeight":"default",
 "recordClickAction":"default","backgroundColor":"#ffffff",
 "columnData":{"config":{"email":{"type":"text","active":true,"componentId":"Input"}},
               "order":["nombre","apellido","email"]}}

{"id":2,"componentId":"Stat","label":"Total proyectos","spreadsheet":93011,"valueType":"calculated",
 "metric":"Count","field":"nombre_proyecto","operator":"equals","size":"medium","columnSpan":1,"rowSpan":1}
// metric: Count | Unique Count | Sum | Average ...

{"id":3,"componentId":"Chart","label":"Resistencias","spreadsheet":93015,"chartType":"PieChart",
 "variant":"Doughnut","labelKey":"nombre","valueKey":"resistencia_termica_m2_K_W","columnSpan":2,"rowSpan":1}

{"id":4,"componentId":"Grid","label":"Proyectos","spreadsheet":93011,"gridMode":"dynamic",
 "gridColumns":2,"cardWidth":"220px","fields":[{"id":1,"key":"nombre_proyecto","fontStyle":"headingLg"}],
 "showCreate":true,"columnSpan":4,"rowSpan":1}

{"id":5,"componentId":"RichText","label":"Título","content":"<h1>Proyectos</h1>","columnSpan":4}

{"id":6,"componentId":"Row","label":"Fila KPIs","gap":20,"horizontalAlignment":"space-between",
 "verticalAlignment":"flex-start","layoutParent":null}
{"id":7,"componentId":"Button","text":"Nuevo proyecto","type":"primary","icon":"BsPlus",
 "clickAction":1,"layoutParent":6}
```

## Actions (`page.actions`)

```json
{"id":1,"label":"Ir a detalle","steps":[
  {"id":1,"type":"NAVIGATE","destination":"page","page":73075,"parent":null}
]}
```
The editor has 25 step types: `NAVIGATE`, `GOOGLE` (data source request: get / create / edit / delete a row),
`MODAL`, `NOTIFICATION`, `FORM_VALUES`, `FORM_VALIDATION`, `LOGIC`, `LOCAL_STATE`, `CUSTOM_VARIABLE`,
`REFRESH_BLOCKS`, `CSV_DOWNLOAD`, `COPY_TO_CLIPBOARD`, `EMAIL`, `WEBHOOK`, `ZAPIER`, `MAKE`, `OPEN_AI`,
`AI_GENERATE_RECORDS`, `JAVASCRIPT`, `SET_COOKIE`, `SPINNER`, `TIME_DELAY`, `UPDATE_USER`, `LOGOUT`, `WEB_SCRAPER`.
Each has a reference page with a live example (`block_reference("MODAL")`). Steps run in order (`parent` = previous
step id); a later step reads an earlier one's output as `{{ step.<N> }}` ([Templating](reference/templating.md)).
Gotchas found live: `MODAL` shows a custom block (`blockId`), `FORM_VALUES` needs `blocks`, standalone inputs are
`{{ form.<key> }}`.

## App styling (`app.styling`, via `/app_settings/`)

```json
{"theme":"light","blockBorder":true,"blockPadding":"25","blockBoxShadow":true,
 "blockBorderColor":"#d5d7da","blockBorderRadius":"5","buttonBorderRadius":"5",
 "formInputSize":"medium","formInputRadius":"5","blockBackgroundColor":"#ffffff"}
```
Plus `primary_color`, `logo_font`, `navigation` (`type: sidebar|header`, `pageOrder`, colors) and
`custom_javascript`. For a modern look combine this with per-page/per-block `customCss`.
