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

## 2026-12-12 — Phase 11.1: users and access

Sources: editor bundle (Settings › Users `lKr`, User Groups `n2r`, Login & Signup `K0r`/`X0r`, Custom Fields `F0r`,
the live login form, the runtime filter `ud`), help A/7982162, A/8768132, A/7971258 (A/7974437 is a 404 now).
Backup before writing: `backups/35173/20261212-130007-manual.json`; every later write backed up by the client.

- `POST /app_settings/ {user_schema}` → `{}`: field `Team` (Select Design / Development).
- `POST /app_settings/ {user_groups}` → `{}`: `Team` (id 1, default page my-tasks), `Managers` (id 2, default page
  team-overview).
- `POST /create_page/` × 2 (`my-tasks` 100876, `team-overview` 100877), `POST /page/` (compose + `userGroups`
  [1, 2] and [2], `requireLogin`). Validated, no warnings.
- `POST /admin_create_user/ {first_name, last_name, email, role: "user", password, user_groups: {"35173": [1]},
  Team}` → `{new_user: {id, app_id: 35173, can_create_apps: true, ...}}` × 5 (Omar Test, Sofia Demo, Lucas Demo,
  Elena Ward, Nora Nogroup; all `@example.com`). Custom field values are stored on the user (`Team`).
- `POST /admin_edit_user/ {id, user_groups}` changes groups; `{id, password}` answers `{}` but the password does
  **not** change (login still fails).
- `POST /client_user_magic_link/ {id}` → `400 {"error": "This feature is not enabled"}` on the demo's plan.
- `POST /client_login/ {email, password, domain: "frontly-mcp-demo.frontly.ai"}` (no Authorization) → `{token,
  user}`; `https://frontly-mcp-demo.frontly.ai/<route>?magic=<token>` opens the page as that user. Used by the new
  `check_page(as_user=...)`.
- Demo data: Tasks `Owner` options + `Omar` (`set_column_types`), new task row 11 "Access review" (Owner Omar).
- `check_page` (desktop + phone, no JS errors):
  - Omar (Team) on my-tasks: only "Access review", greeting "Hello Omar (Development)"; navigation shows My tasks,
    not Team overview.
  - Omar (Team) on /team-overview: the URL stays, the content is the first page (Projects).
  - Omar moved to Managers: Team overview with every task. Omar with **no group**: Team overview shown too (the
    runtime skips the group check for a signed-in user without groups). Omar back to Team.
  - Signed out on /my-tasks: redirected to /login.
- `POST /app_settings/ {authentication: {enableSignup: false, loginHeader}, default_user_group: 1}` → the login page
  shows "Sign in to the Northwind portal" (as the title and as the button text).
- Sofia, Lucas, Elena and Nora were created before the test password existed: their password is random and cannot be
  changed, so they cannot be used with `check_page(as_user=)`. Omar is the test user.
- Tests: 42 pass.

## 2026-12-12 — Phase 11.2: display conditions and record permissions

Sources: editor bundle (condition evaluator `id`, list evaluator `VF`, operator list of the filter editor, the
detail view `v5n`, list block permission props), help A/8328474, A/7974066, A/8589605.

- **Found (live, signed out):** on the public *Projects* page a click on a row opened the default detail view with
  editable fields and a *Delete* button (`showEdit` / `showDelete` default to true; Delete was not pressed). Fixed
  with `permissions={"edit": False, "delete": False}` on Projects, Tasks (`tools/pages/demo_portal.py`) and the
  gallery Timeline (`tools/pages/gallery.py --only gallery-data`): `POST /page/` × 5, then the detail view showed a
  read-only card with no buttons.
- `POST /page/` my-tasks with `displayConditions [{value1: "{{ user.Team }}", operator: "equals", value2: "Design"}]`
  on a RichText and `showEdit: true, showDelete: false, editConditions` on the Table.
- **Found:** record permission conditions are evaluated without the record (`passesDisplayConditions({conditions})`,
  no context). With `editConditions "{{ record.Status }} != Done"` the Done task "Permissions audit" (new demo row 12,
  owner Omar) was still editable. With `"{{ user.Team }} == Design"`: Omar (Development) got a read-only detail and
  no design note; Omar with Team = Design (`/admin_edit_user/ {id, Team}`) got the note and editable fields; Team
  set back to Development.
- Shorthand `show_if` / `run_if` / `permissions` and validator rules; tests: 45 pass.

## 2026-12-12 — Phase 11.3: data relations and refreshing fields

Sources: editor bundle (Settings › Data Relations `V2r`, relation columns `dd` / `Agn`, data source page "Refresh
Fields" `y0r`, `GET_ALL` call), help A/8022597, A/9948879.

- `POST /app_settings/ {data_relations: [{id: 1, sheet1: Projects, column1: "Code", sheet2: Tasks, column2:
  "Project", display_column: "Project", relationId: ""}]}` → `{}`.
- Public *Tasks* page with the column `Project__Client` (`tools/pages/demo_portal.py`): `check_page` signed out shows
  the clients (Bluebird Bakery, Cedar Dental...) on desktop and phone (the first phone run caught the page still
  loading; a second run passed).
- Demo sheet, Tasks tab (Google Sheets connector): header `Priority` added (two values), then `Reviewer` added and
  later cleared.
- **Found:** a plain `GET_ALL` (`list_rows`) already updates the stored `headers` (Reviewer appeared without a
  refresh, with no field settings). `GET_ALL` + `refresh_object {auto_detect_types: false, disable_new_fields:
  false}` gave Priority `{type: text, componentId: Input, active: true}`; with `disable_new_fields: true` Reviewer got
  `active: false`; after clearing the header the refresh dropped Reviewer. Owner kept its Select options
  (`types_changed: []`).
- One `/config/` read timed out (60 s) before a refresh; nothing was written; the retry worked. The CLI now reports
  network errors in one line.
- Tests: 47 pass.

## 2026-12-12 — Phase 11.4: custom blocks

Sources: editor bundle (save-as-custom-block dialog, Settings › Custom Blocks, the block picker that places
`{componentId: "Custom", customBlock}`, the MODAL step runner, `saveCustomBlockChanges`), help A/9302501, A/9341549.

- `POST /custom_blocks/ {config: {name: "Team guidelines", reusable: false, repeating: false, blocks, actions}}` →
  id 9960; `{name: "Task card", reusable: true, repeating: true, ...}` → id 9961. Blocks built from a compact layout
  (Column + Texts with `{{ record.Task }}` ...), validated first.
- `POST /page/` team-overview (via `tools/pages/demo_users.py`): Button with a MODAL step `{blockId: 9960}` and
  `{componentId: "Custom", customBlock: 9961, spreadsheet: Tasks, resultsPerPage: 6}`.
- `check_page --as-user` (Omar moved to Managers, then back to Team), desktop + phone, no JS errors: the cards show
  "Lucas · In progress · due 2026-12-18" (one per task); pressing *How we work* shows the modal text.
- `PATCH /custom_blocks/9961/` (new description) → `{}`, read back in the config. `delete_custom_block "Task card"`
  was refused by the tool because team-overview uses it (nothing sent).
- Not covered: inputs of reusable custom blocks (`{{ input.x }}`, the key format is not clear in the bundle) and
  custom detail views (`recordClickAction: "custom"`, which uses blocks with `parent: <list block>`, not custom
  blocks).
- Tests: 48 pass.

## 2026-12-12 — Phase 11.5: scaffold_crud

- `frontly scaffold-crud Clients --columns Client,Contact,City,Since --fields Client,Contact,Email,City,Since
  --delete --groups Managers` (dry run, then `--yes`): `POST /create_page/` ×3 → clients 100878, clients-detail
  100879, clients-form 100880; `POST /page/` ×3 (composed, theme modern-light, `userGroups [2]`, requireLogin);
  `POST /app_settings/ {navigation}` (detail and form hidden). Also in `tools/pages/demo_users.py`.
- **Bug found and fixed in `compose`:** `onRecordClick` with steps was saved as `recordClickAction: <action id>`.
  The live app (bundle `recordClick`) only knows `default`, `custom`, `action`, `none` and treats anything else as
  `default`: the row click opened the built-in detail view instead of navigating. Now `recordClickAction:
  "action"` + `customRecordClickAction: <id>`. No other demo page used it. Validator warns on other values.
- **Found:** signing in through `?magic=<token>` sends the user to their group's default page (team-overview for
  Managers); earlier checks happened to test that page. `check_page --as-user` now opens the requested page again.
- Playwright flow as Omar (moved to Managers, then back to Team), desktop: list shows the 5 clients and *New
  client* → create form only → filled (Client "Zephyr Test Studio", Contact, `mia@example.com`, City, Since;
  without Since the form says "This field is required") → *Create* → back on the list with the new row → row click
  → `/clients-detail?id=6` with the e-mail → *Edit* → edit form prefilled → City changed, *Save* → list shows it →
  *Delete* → back on the list. Debug runs had left two more test rows; they were deleted the same way. Clients
  sheet back to its 5 rows. No JS errors.
- As Omar in Team: `/clients` shows the first page (Projects), not the clients list or *New client*. Signed out:
  `/login` on desktop and phone.
- Tests: 51 pass (scaffold dry run and write, cards view, onRecordClick mapping).

## 2026-12-12 — Phase 11.6: translations

Sources: editor bundle (Settings › Translations `e2r`, selector `translations` = `activeApp.translations`, the
runtime's `get(translations, "<key>", "<English>")` calls), help A/9124304.

- Format: `app.translations = {<key>: <text>}`, saved whole with `POST /app_settings/ {translations}`. 112 keys:
  filters, upload widget, form, login, validation, calendar, detail view, password reset, user profile,
  confirmation, operators, others. The calendar month names are listed in the editor but no runtime code reads
  them. Page texts and the login header are not translations.
- `frontly translations-set '{"validationRequired": "Este campo es obligatorio.", "searchText": "Buscar",
  "noResultsMatch": "Ningún resultado coincide con la búsqueda"}'` (dry run, then `--yes`) → `{}`.
- `check_page request --submit "Send request"` signed out, desktop + phone: *Este campo es obligatorio.* under each
  required field, no English message. Playwright on `/tasks`: the search box placeholder is *Buscar*; searching
  `zzzz-no-match` shows *Ningún resultado coincide con la búsqueda*.
- Kept on the demo as the live example (`tools/pages/demo_users.py`).
- Tests: 52 pass.

## 2026-12-12 — v0.2.0 released

Approved by Roberto. `pyproject.toml` 0.2.0; changelog sections 0.2.0 (Phase 11 + Phase 10) and 0.1.0; roadmap,
README, site home, testing guide, prompts, client portal example and `docs/PROJECT.md` brought up to date (63 MCP
tools, 52 tests, 76 of 126 features supported). Tag `v0.2.0`; pushed to GitHub (the docs workflow publishes the
site).

## 2026-12-12 — demo data cleanup

- Demo sheet, Clients `Phone`: the 5 cells showed `#ERROR!` (values starting with `+` read as formulas). Rewritten as
  text (`'+1 503 555 0101` ... `'+1 512 555 0105`, fictional 555 numbers). `frontly rows 114983` returns them as text.
- Test users Sofia Demo, Lucas Demo, Elena Ward and Nora Nogroup are kept (decision by the owner): they are
  fictional, cannot sign in (random passwords) and appear in the docs examples.
- `uv.lock` added to `.gitignore`.
