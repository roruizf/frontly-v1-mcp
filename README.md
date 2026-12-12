# frontly-v1-mcp

**Unofficial** MCP server and CLI that let an agent (Claude) build apps in **Frontly V1**
(the classic editor at `https://app.frontly.ai`; it does **not** cover V2 at `v2.frontly.ai`).
Based on reverse engineering of the web editor: it may stop working if Frontly changes something.

**Not affiliated with Frontly.** "Frontly" is a trademark of its owner. MIT licensed (see `LICENSE`).

**Documentation:** https://roruizf.github.io/frontly-v1-mcp/ (installation, connecting Claude, guides, examples,
generated MCP and CLI reference).

## What it does

- Read apps, pages, data sources and blocks; build or change pages with validation, a diff and a backup before
  every write; compact page layouts and themes.
- Google Sheets: import tabs, set column types, read and write rows (with type checks), run quote calculators.
- Users and access: user groups, page access by group, user fields, sign-up and login settings, test users;
  display conditions and record permissions; data filtered by the signed-in user.
- Relations between data sources, custom blocks (modals, repeating cards), translations of the built-in texts, and
  `scaffold_crud`: list, detail and form pages for a data source in one call.
- Check the result like a visitor: desktop and phone, signed out, signed in or as a test user, filling and
  submitting forms.
- Apps as code: pull an app to JSON files, diff, push the changed pages.
- Safety: dry run by default, local backups and rollback, an allowlist of apps that may be changed, read-only mode.

## Quick start

```bash
uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python -e '.[dev,screenshot]'
read -rs "T?Token: " && printf 'FRONTLY_TOKEN=%s\nFRONTLY_APP_ID=12345\nFRONTLY_ALLOWED_APPS=12345\n' "$T" > .env \
  && unset T && chmod 600 .env       # token = the accessToken cookie of app.frontly.ai
.venv/bin/frontly apps               # confirms the token works
claude mcp add frontly-v1 -- "$PWD/.venv/bin/python" -m frontly.server
```

Replace `12345` with a test app of yours. Details: *Get started* on the documentation site.

## Example app

`examples/frontly-mcp-demo/` is a pulled copy (`frontly pull`) of the demo app used in the documentation: a client
portal for a fictional studio, with a projects dashboard, tasks, a public request form and a public quote
calculator (`tools/pages/demo_portal.py`), plus pages for signed-in users by group, custom blocks, a clients CRUD
and translations (`tools/pages/demo_users.py`).

## Repository

```
frontly/            client, validation, compose, shorthands, conditions, users, relations, custom blocks, scaffold,
                    translations, row types, themes, visitor test, apps as code, MCP server, CLI
themes/             theme JSON files
tools/              block catalog extractor, reference generator, screenshot tool, demo app build script
tests/              offline tests (httpx.MockTransport)
docs/               documentation site + agent notes (PROJECT, PLAN, PROGRESS, API, BLOCKS; not all published)
docs/blocks/        block and action-step catalog (generated from the editor bundle)
examples/           the demo app as JSON files
```

Agent context: `CLAUDE.md`, `docs/PROJECT.md`, `docs/PLAN.md`, `docs/PROGRESS.md`.

## Development

```bash
.venv/bin/python -m pytest -q
.venv/bin/python tools/gen_reference.py        # after changing frontly/server.py or frontly/cli.py (a test checks it)
uv venv --python 3.12 .venv-docs && uv pip install --python .venv-docs/bin/python -r requirements-docs.txt
.venv-docs/bin/mkdocs serve                    # http://127.0.0.1:8000
```

The block catalog comes from the Frontly editor bundle, which is third-party code and is not in this repository. To
regenerate it, save the editor's `main.*.js` from `app.frontly.ai` (DevTools → Sources) into `research/` (git-ignored)
and run `node tools/extract_blocks.js research/<file>.js > docs/blocks/catalog.json` and
`.venv/bin/python tools/gen_block_docs.py`.

If an endpoint fails: do the action in the editor with DevTools open, copy the request as cURL and compare it with
what the client sends (`frontly/client.py`).
