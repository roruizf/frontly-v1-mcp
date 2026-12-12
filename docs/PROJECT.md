# Project: frontly-v1-mcp

## What it is

An **unofficial MCP server + CLI** that lets an AI agent (Claude) **build and modify apps in
Frontly V1** without having to put them together by hand in the editor.

- **Frontly** (frontly.ai) is a no-code web app builder on top of Google Sheets, Frontly DB, Supabase, etc.
- **V1** = the classic editor at **`https://app.frontly.ai`**. It is the stable version and the one this project covers.
- **V2** = `https://v2.frontly.ai`. Visually better, but its development was left half-finished. **Out of scope**
  except for the optional exploration phase (see PLAN.md).
- Frontly is **not under active development** (but online). The owner has a lifetime license (AppSumo).
  That is why the project must be **lightweight** and prioritize **backups** of the existing apps.

## Why

Frontly has no public API for the builder (only a records "Database API", which is useless for
building apps). Building pages by hand takes time. The V1 editor does internally use a REST API that
stores each page as JSON: if an agent can read and write that JSON, it can build apps.

## How it was discovered (reverse engineering)

1. A HAR of the V1 editor was recorded while adding a block and saving.
2. The editor's JS bundle was analyzed (`research/frontly-v1-editor-main.6940c693.js`).
3. Findings:
   - Backend: `https://frontly-ai-api-976633662753.us-central1.run.app`
   - Auth: `Authorization: Token <cookie accessToken>`; params `app_id` + `domain=app.frontly.ai`
   - `GET /config/` returns the full app **encrypted with AES-256-ECB** (fixed key in the JS) → decryption solved.
   - `POST /page/` saves the full page (blocks + actions). Verified in HAR.
   - ~80 more endpoints identified in the JS (create/duplicate page, history, settings, data sources, AI...).

## Scope

**In:** read apps/pages/data sources; create, duplicate, save and restore pages; app styling;
add Google Sheets data sources; backups; block schema documentation; prompts/flow so that
Claude designs attractive pages using custom CSS.

**Out:** deleting apps or data sources, owner and admin accounts, V2 (except exploration). Since 0.2.0 end
users (for access and tests), rows (with type checks), groups, relations, custom blocks and translations are in.

## Current status (2026-12-12, v0.2.0)

| Component | Status |
|---|---|
| `/config/` decryption | ✅ verified against real Frontly |
| Client (`frontly/client.py` + mixins) | ✅ verified against real Frontly + 52 offline tests (v0.2.0) |
| MCP (`frontly/server.py`, 63 tools) | ✅ starts; same code paths as the client |
| CLI (`frontly/cli.py`) | ✅ |
| Block/action catalog (`docs/blocks/`) | ✅ 34 blocks, 24 step types, extracted from the editor bundle |
| Page endpoints, page history, `/app_settings/` | ✅ verified (see `docs/API.md`, `docs/PROGRESS.md`) |
| Data source endpoints | ✅ import, options, rows, refresh fields, relations verified (see `docs/API.md`) |

## Risks

- Unofficial API: it may change → keep everything behind `client.py` and re-capture a HAR if it fails.
- Unmaintained platform: it may disappear → periodic `backup-all`, data in Sheets/Supabase.
- Session token with full access to the account → only in environment variables, never in git or logs.
- A malformed `save_page` can break a page → dry-run, automatic backup, work on copies.

## Test app

**Frontly MCP Demo** — `app_id = 35173`, `https://frontly-mcp-demo.frontly.ai`: a client portal for a fictional
studio (Northwind). Google Sheet tabs Clients, Projects, Tasks, Requests, Quote, Quotes. Pages: projects, tasks,
request (public form), quote (public quote calculator). Built by `tools/pages/demo_portal.py`; a pulled copy is in
`examples/frontly-mcp-demo/`.
