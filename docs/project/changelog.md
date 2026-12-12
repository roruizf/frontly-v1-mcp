# Changelog

## 0.2.0 (2026-12-12)

Users and access, conditions, relations, custom blocks, `scaffold_crud` and translations (Phase 11), on top of the
coverage map of Frontly V1 (Phase 10). 63 MCP tools; 76 of 126 features supported
([coverage](../reference/coverage.md)).

### Phase 11: the fundamental gaps

- **[Users and access](../guide/users.md)**: custom user fields (`set_user_fields`), user groups with a default
  page (`set_user_groups`), page access by group (`set_page_access`), end users (`list_users`, `create_user`,
  `update_user`, `delete_user`), login and sign-up settings (`set_signup_settings`), `user_login_link`, and
  `check_page(as_user=..., absent=[...])` to visit a page signed in as a test user. Verified on the demo app:
  a signed-in user with **no group sees every page**.
- **[Conditions and record permissions](../guide/conditions.md)**: `show_if` (pages, blocks, fields, columns, menu
  items), `run_if` (action steps) and `permissions` (`create` / `edit` / `delete`: true, false or conditions)
  shorthands; conditions as text (`"{{ user.Team }} == Design"`), lists or `{"any": [...]}`. Validator: unknown
  operators, AND/OR mixed, `date_in_range` without `start|end`, fixed-text comparisons, `{{ record.x }}` in record
  permissions (empty there), list blocks on public pages that let anyone edit or delete records.
- **[Relations](../guide/data.md#relations-between-data-sources)** (`set_relations`, `list_relations`) and
  **[refreshing fields](../guide/data.md#when-the-sheets-columns-change)** after the sheet changes
  (`refresh_fields`, types kept unless `auto_detect_types`). Validator: `x__y` columns without a relation.
- **[Custom blocks](../guide/building-pages.md#custom-blocks)**: `create_custom_block` (from a compact layout;
  standard, reusable or repeating), `update_custom_block`, `list_custom_blocks` (with the pages using each),
  `get_custom_block`, `delete_custom_block` (refused while used). `compose_page`: `{"custom_block": ...}` items and
  the `{"modal": ...}` step. Validator: Custom blocks pointing at missing, standard or data-less repeating blocks.
- **[`scaffold_crud`](../guide/building-pages.md#a-whole-crud-in-one-call-scaffold_crud)**: list, detail and form
  pages plus navigation and group access for one data source, in one call (table or repeating cards).
- **[Translations](../guide/translations.md)** of the built-in public texts: `list_translations`,
  `set_translations` (112 keys from the editor, merged, unknown keys refused).
- Fix: `compose_page` saved `onRecordClick` steps as `recordClickAction: <id>`, which the live app treats as the
  default detail view; they are now `recordClickAction: "action"` + `customRecordClickAction`. Validator rule.
- `check_page(as_user=...)` comes back to the requested page after the sign-in sends the user to their group's
  default page.
- The CLI prints network errors (timeouts) as one line instead of a traceback.
- Demo app: the public *Projects* and *Tasks* tables and the gallery Timeline let signed-out visitors edit and
  delete records (Frontly's default); their detail views are now read-only.
- Validator: `userGroups` that are not groups of the app; `userGroupPermissions` (the editor's field name) saved
  instead of `userGroups`.

### Phase 10: coverage

- **[Coverage of Frontly V1](../reference/coverage.md)**: 125 features from the editor code, Frontly's help center and
  the demo app, each with its status (60 supported, 34 partial, 24 gaps, 7 out of scope).
- **[Gallery](../examples/gallery.md)**: a live example of all 34 blocks and 25 action steps on the demo app; every
  page of the block catalog now shows a real example.
- **`set_navigation`** (CLI `navigation`): page order and pages hidden from the navigation bar, header or sidebar.
- **[Templating](../reference/templating.md)** reference: every `{{ }}` context, step outputs, increments.
- Catalog: the `OPEN_AI` step was missing and the `GOOGLE` step had no fields.
- Fixed: the `fields` / `columns` shorthands no longer overwrite the card fields of Grid, Kanban and Calendar or
  the board columns of Kanban.
- Validator: MODAL without a custom block, FORM_VALUES without target blocks, Menu and TextButtonRow pointing at
  missing actions, `| increment`.

## 0.1.0 (2026-12-12)

The first usable version. Its changes, newest first:

### Public release

- **Demo app** for the documentation: a client portal for a fictional studio (`tools/pages/demo_portal.py`,
  `examples/frontly-mcp-demo/`). The examples now use it.
- **`set_data_source_options`** (`allow_public_access`, `title`) and a validator warning when a public page reads a
  data source that is not public.

### Rows, field rules, visitor test, apps as code

- **Allowed apps and read-only mode** (`FRONTLY_ALLOWED_APPS`, `FRONTLY_READONLY`), enforced on every write.
- **Row tools**: `list_rows`, `get_row`, `create_row`, `update_row`, `delete_row`, with column-type checks
  (whole numbers, decimals, dates in the app's format, yes/no, options, text that would become a formula).
- **Column types**: `set_column_types`.
- **Field rules** checked by `validate_page`, following Frontly's own validator (see
  [Forms, field types and validation](../guide/fields.md)).
- **Visitor test**: `check_page`, desktop and phone, signed out or in, fill, submit, expected texts.
- **Apps as code**: `pull` / `diff` / `push`.
- **CLI parity**: `compose`, `app-create`, `sheet-connect`, `column-types`, `rows`, `row-*`, `quote`,
  `check-page`, `pull`, `diff`, `push`.

### Quote calculators and themes

- **Quote calculators and Google Sheets.** `connect_google_sheet` (import tabs as data sources) and `run_quote`
  (test a QuoteCalculator); `create_app` can copy the Google connection from another app. First real app: a public
  quote calculator (see the [example](../examples/quote-calculator.md)).
- **Themes.** Media queries in themes for phone-friendly spacing.
- **Documentation site** (this site), with the MCP and CLI references generated from the code.
- **compose_page**: whole pages from a compact layout with rows, columns and actions.
- **Undo and safety**: block shorthands, page diff on every dry run, local backups with `rollback_page` and
  `recreate_page`, screenshots of the live page, a full CLI.
- **Foundations**: API client with decryption and cache, validation against a block catalog extracted from the
  editor, block-level edits, themes, MCP server, offline tests.
