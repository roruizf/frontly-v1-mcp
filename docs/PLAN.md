# Execution plan — frontly-v1-mcp (Frontly V1)

The agent runs the phases **in order and autonomously**. When each phase ends it updates
`docs/PROGRESS.md` (what was done, what was verified, problems, decisions) and commits in git.
It only stops to ask at the **checkpoints** (🛑).

## Phase 0 — Setup
- [ ] `git init`, first commit (respecting `.gitignore`).
- [ ] Create venv, `pip install -e .`, check that `python -m frontly.server` starts.
- [ ] 🛑 Ask the user to set `FRONTLY_TOKEN` (`accessToken` cookie from app.frontly.ai) and
      `FRONTLY_APP_ID=<test app>`. The agent must **not** try to obtain the token on its own.
- [ ] `frontly apps` → must list 12 apps. If it returns 401: ask for a new token.

## Phase 1 — Backup (mandatory before writing anything)
- [ ] `frontly backup-all` → `backups/<app_id>/...json` for the 12 apps.
- [ ] Check that each backup has `pages` and `spreadsheets`. Record sizes in PROGRESS.md.

## Phase 2 — Verify the API against real Frontly (test app only)
For each endpoint, in this order, test and document in `docs/API.md` (move from "untested" to "verified"):
- [ ] `GET /config/` (should already work)
- [ ] `POST /page/`: change the `label` of a block on page `zre` (100858) and revert.
- [ ] `POST /create_page/` → page `agente-test`.
- [ ] `POST /duplicate_page/` on `agente-test`.
- [ ] `GET /page_history/?id=` and `POST /page_history/` (restore).
- [ ] `DELETE /page/` **only** on pages created by the agent (`agente-test*`).
- [ ] `POST /app_settings/`: change and revert `primary_color`. Find out whether it requires the full object.
- [ ] `POST /sheet_management/` + `/import_tabs/`: only read the flow in the JS; 🛑 ask before adding data sources.

If an endpoint fails: look in `research/frontly-v1-editor-main.6940c693.js` for how the editor calls it
(`grep -o '.\{300\}"/endpoint/".\{300\}'`). If it is still unclear, 🛑 ask the user to perform the action
in the editor with DevTools open and pass along the *Copy as cURL* (without the token).

## Phase 3 — Block catalog
Goal: the agent knows how to configure each block without guessing.
- [ ] Extract from the JS bundle, for the main blocks (Table, Form, Grid, Kanban, Calendar, Chart, Stat,
      InfoList, Row, Column, Button, RichText, Image, Map, Timeline, Progress), the properties the editor
      offers and their default values (look for the definition of each componentId and its `properties`).
- [ ] Collect real examples from the 12 apps (`block_examples`).
- [ ] Generate `docs/blocks/<Component>.md` with properties, valid values and 1–2 JSON examples.
- [ ] Same for action steps (`NAVIGATE`, `MODAL`, `FORM_VALUES`, `NOTIFICATION`, `LOGIC`...).
- [ ] Expose in the MCP a `block_reference(component_id)` tool that returns that doc.

## Phase 4 — MCP improvements
- [ ] Stronger validation in `save_page` based on the catalog (required props, existing `spreadsheet`,
      fields that exist in the data source, `clickAction` points to a real action).
- [ ] High-level tools: `add_block(page_id, block)`, `update_block(page_id, block_id, changes)`,
      `remove_block(page_id, block_id)` (read the page, modify, save with backup).
- [ ] `delete_page` restricted to pages created in the session or with explicit confirmation.
- [ ] Tests with `httpx.MockTransport` (no network) for the client.
- [ ] Reduce repeated calls to `/config/` (cache with invalidation after writes).

## Phase 5 — Modern visual design on V1
- [ ] Research what CSS V1 accepts: `page.customCss`, per-block CSS, `app.styling`, `custom_javascript`.
- [ ] Create 1–2 "themes" (`themes/*.json`: styling + CSS) with a modern look (typography, spacing,
      cards, soft shadows, coherent palette).
- [ ] `apply_theme(theme)` tool (experimental, with backup).

## Phase 6 — Pilot
- [x] A redesigned calculation page built with `compose_page` on a test app (2026-12-12): KPIs, table + chart,
      form, theme. Lessons are in the *Building pages* guide.

## Phase 7 — Final documentation
- [ ] Updated README (installation, usage, limitations).
- [ ] `docs/PLAYBOOK.md`: how to ask Claude for a new app (sample prompts, recommended flow).

## Phase 8 (optional) — V2 exploration
- [ ] Only if the user asks for it. Check whether `v2.frontly.ai` uses the same backend/schema; short report.

## Phase 9 — Tooling round 2 (requested by Roberto 2026-12-12: "keep building the MCP/CLI and the code")
- [x] Shorthands that expand to the verbose JSON the editor expects: Table `columns`, Form `fields`, hidden
      `filters` (fixes gotchas found in the pilot: hidden relation columns, filter format).
- [x] `page_diff`: block-level diff (added / removed / changed properties) in every dry run.
- [x] In-place rollback from local backups (`list_backups`, `rollback_page`) — `page_history` restore creates a new page;
      `recreate_page` from a backup for pages that were deleted (hard delete).
- [x] `screenshot` MCP tool returning the image (optional extra `[screenshot]` with Playwright).
- [x] CLI parity with the MCP (validate, diff, add/update/remove block, delete page, themes, screenshot, backups, rollback).
- [x] Tests for all of the above (offline).

## Phase 10 — Research: is every Frontly V1 fundamental understood? (agreed with Roberto 2026-12-12)
Goal: an evidence-based map of Frontly V1 features, so v1.0 is defined by coverage, not by what we happened to need.
Read-only research; writes only on the demo app (35173), with backup and dry run, to confirm a behaviour.

1. **Sources**, most authoritative first: the editor bundle in `research/` (if missing, save `main.*.js` from
   app.frontly.ai, see README); the live editor and the `/config/` of the demo app 35173 (and, read-only, other apps of
   the account); Frontly's official help center / docs, changelog and official video tutorials (V1 only: discard
   anything that is about v2.frontly.ai); the app templates Frontly offers.
2. **Inventory** in `docs/reference/coverage.md` (public page, add it to the nav), one row per feature:
   Area | Feature | Source (link or bundle symbol) | Understood (where documented) | Tool (MCP/CLI) |
   Verified live (date, app) | Status: supported / partial / gap / out of scope.
   Areas to cover at least: app settings and navigation (header, sidebar, page order, default and hidden pages,
   SEO/meta, favicon, custom domain, translations, date format); users and access (sign-up, login methods, magic
   link, user groups, page access by group, user fields, `UPDATE_USER`, `{{ user }}` variables, data filtered by
   the signed-in user); data sources (Google Sheets, Frontly DB, Supabase, Airtable, REST/other, relations,
   smart/AI fields, refresh, public access); all 34 blocks and 24 action steps of `docs/blocks/catalog.json`
   (today about 10 blocks and 4 steps were used live); templating (`{{ }}` contexts, params, local state,
   custom variables, conditional visibility, logic); integrations (e-mail, webhooks, Make, Zapier, Stripe/payments,
   AI keys, AIBlock/Chatbot); styling and mobile; publishing (published, requireLogin, subdomains); plan limits
   that change what is possible.
3. **A live example of every block and action step** in the demo app (a `gallery-*` page per area, fictional data),
   checked with `check_page`; then `frontly --app 35173 backup` (reason `full`) and `tools/gen_block_docs.py`, so
   `docs/blocks/` has a real, public-safe example of each (today: 7 blocks, 2 steps).
4. **Close the cheap gaps** found on the way (docs, block reference notes, validator rules) and record every
   verification in `docs/PROGRESS.md`.
5. 🛑 **Propose Phase 11** to Roberto: the gaps ranked by how often a real app needs them, each with effort and
   risk. Build nothing big before he chooses.

Status (2026-12-12): steps 1–4 done (coverage page, gallery pages, catalog fix, `set_navigation`, templating
reference, validator rules; see `docs/PROGRESS.md`). Step 5 done: Roberto chose the scope of Phase 11.

Done when every row has a status and a source, the site builds (`mkdocs build --strict`), tests pass.

## Phase 11 — Close the fundamental gaps chosen by Roberto (→ v0.2.0)
Scope chosen by Roberto on 2026-12-12 (items 1–6 of the Phase 10 proposal; the rest stays in
`docs/project/roadmap.md`, "Pending after 0.2.0"). Each item: research in the bundle and the V1 help center, tool
(MCP + CLI) with `dry_run`, test, live example on the demo app 35173, coverage row updated, `docs/PROGRESS.md` entry.

1. **Users and access**: sign-up and login settings, user groups, page access by group (`userGroupPermissions`),
   custom user fields (`user_schema`), test users on the demo app with their login link, data filtered by the
   signed-in user (`{{ user.x }}`). Verify in the browser as a signed-in test user. Test users use invented
   names and `example.com` addresses.
2. **Display conditions and record permissions**: shorthand and validator rules.
3. **Data relations** (`data_relations`) and **refreshing data source headers**. The data source save replaces the
   whole object: start from the current one, `dry_run` first.
4. **Custom blocks tool** (create, edit, list), used by `MODAL` and detail views.
5. **`scaffold_crud`**: list, detail and form pages plus navigation for one data source, in one call (uses 2–4).
6. **Translations** of the public texts (first find the format in the editor).
7. 🛑 Release v0.2.0: changelog, version bump, tag; ask Roberto before pushing.

Status (2026-12-12): items 1–6 done (see `docs/PROGRESS.md`); item 7 approved by Roberto and released as v0.2.0.

Done when each item has a tool, a test, a live example and a `supported` row on the coverage page; the site builds
(`mkdocs build --strict`); tests pass.

## v1.0.0 criteria
- Every row of the coverage page is supported-and-verified or explicitly out of scope.
- From one prompt, an agent builds a new app with sign-in, a list/detail/form over a data source, a public form,
  and passes `check_page` on desktop and phone, without touching the editor.
- Docs and the generated reference match the code; CI green.

## Standing rules
- Experiments only on the demo app (35173), unless explicitly permitted. Public files use only demo data.
- Never delete apps or data sources. Never delete pages the agent did not create.
- Backup before every write (the client already does this). Never commit `backups/` or the token.
- When in doubt about something destructive: 🛑 ask.
