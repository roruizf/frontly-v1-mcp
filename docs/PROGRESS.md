# Progress log

The log before the public release (2026-12-12) was kept private because it described real apps. Everything it
verified is recorded in `docs/API.md`, `docs/BLOCKS.md`, the guides on the documentation site and the changelog.
New entries go below, newest last, and use only the demo app (35173) or invented data.

## 2026-12-12 — demo app and public release

- Demo app **Frontly MCP Demo** (35173, `frontly-mcp-demo.frontly.ai`), created with `create_app(...,
  copy_data_integrations=True, from_app_id=<an app with Google connected>)`. Sheet tabs Clients, Projects, Tasks,
  Requests, Quote, Quotes imported with `connect_google_sheet`; column types set; `date_format` YYYY-MM-DD HH:mm.
- Pages built by `tools/pages/demo_portal.py`: projects (stats, table, chart), tasks, request (public form with field
  rules), quote (public `QuoteCalculator` saving to Quotes). `check_page` OK on desktop and phone, signed out;
  form empty submit shows 3 required messages; quote 8 pages + online store = 6600 USD as in the sheet; test rows
  deleted.
- **Found:** public pages show no data until the data source has `allow_public_access: true` (tables, stats, charts);
  forms that only create rows and quote calculators work without it. New `set_data_source_options` and a validator
  warning for public pages that read a private data source.
- **Found:** when the first original column holds dates, the `frontly_id` column Frontly inserts inherits the date
  format: id 1 shows as `1899-12-31` and the next row gets a duplicate id. Format column A as a plain number right
  after importing.
- Validator: no "does not hide other columns" warning when a Table lists every column.

## 2026-12-12 — Phase 10: coverage of Frontly V1

Sources: the editor bundle (settings panels, action runner, template resolver), Frontly's help center (*Frontly V1*
collection, about 60 articles read), the demo app. Result: [coverage](reference/coverage.md), 125 rows
(60 supported, 34 partial, 24 gaps, 7 out of scope). Backups before writing: `backups/35173/20261212-113956-manual.json`;
after: `...-115353-full.json`.

- **Catalog fix:** `tools/extract_blocks.js` missed `OPEN_AI` (its definition starts with `return n=...,{label`) and
  failed on `GOOGLE` (8 arguments, calls `.map` on `ru.get` defaults). Now 34 blocks and 25 steps; blocks unchanged.
- **Shorthand bug:** `fields` / `columns` turned `Grid`/`Kanban`/`Calendar` card `fields` and `Kanban` board
  `columns` into `fieldData` / `columnData`. Now skipped when the key is a real property of the block. Test added.
- `POST /custom_blocks/ {config:{name, description, reusable:false, repeating:false, blocks, actions}}` → the block
  with `id` (one created: "Gallery modal").
- `POST /create_page/` × 7 (`gallery-content`, `-layout`, `-data`, `-inputs`, `-ai`, `-actions`, `-integrations`),
  then `POST /page/` each (validated, backed up). `check_page` desktop + phone: all OK, no JS errors (ai and
  integrations signed in). The only failed requests: Frontly's own branding JSON (404 on Cloudinary, harmless) and
  `/chatbot/create_ai_thread/` 404 (Chatbot without AI settings).
- Clicked in a browser on `gallery-actions` / `gallery-inputs` / `gallery-content`: NOTIFICATION, NAVIGATE with params
  (`/projects?from=gallery`), LOCAL_STATE (`{{ localState.counter.increment.1 }}` → 2 after two clicks), LOGIC
  (`item,item`), COPY_TO_CLIPBOARD (clipboard read back), SET_COOKIE (`{{ cookies.gallery_demo }}` → `set`),
  SPINNER + TIME_DELAY, JAVASCRIPT (`{{ step.1 }}` → 42), CSV_DOWNLOAD (`clients.csv`, every column), GOOGLE get
  (`POST /google_sheets_anonymous/`, `{{ step.1.Client }}` → Bluebird Bakery), MODAL (custom block shown),
  FORM_VALUES (`blocks:[50]` → input set), FORM_VALIDATION ("This field is required."), Button, Icon, Menu item,
  TextButtonRow. REFRESH_BLOCKS ran with no visible change.
- **Found:** standalone inputs are `{{ form.<key> }}` (`{{ input.<key> }}` is empty); `TextButtonRow` shows the
  action's label; a literal `{{ ... }}` in RichText is always evaluated; `| increment` is not syntax; Chart2 ignored
  `groupByField` (one bar per row); Map showed "didn't load Google Maps correctly" (no coordinate columns either);
  the demo sheet's Clients `Phone` column shows `#ERROR!` (values starting with `+` read as formulas).
- **Navigation:** `POST /app_settings/ {navigation: {..., pageOptions}}` had no effect on the live app; the live app
  reads `navigation.pageOrder`. With `pageOrder` the gallery pages disappeared from the bar at once and the order
  became Projects, Tasks, Request a project, Get a quote. New tool `set_navigation` (MCP, CLI `navigation`), run on
  the demo with a dry run first.
- Validator: MODAL without `blockId`, FORM_VALUES without `blocks`, Menu / TextButtonRow pointing at missing actions,
  `| increment`. Tests: 38 pass.
