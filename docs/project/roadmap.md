# Roadmap

## Where we are: v0.1.0, first usable version (2026-12-12)

Complete for the way it has been used: build and change pages (Google Sheets data, tables, forms, stats, charts,
quote calculators), themes, backups and rollback, row tools with type checks, field rules, the visitor test on
desktop and phone, apps as code, write limits. Two real apps were built with it.

**Mapped in Phase 10** ([coverage](../reference/coverage.md)): all 34 block types and 25 action steps have a live
example; 125 features have a status. The main gaps are users and access (groups, page access, sign-up settings,
user fields), relations, Frontly DB, custom variables and content library, translations and display conditions.

## Plan

| Version | Content |
|---|---|
| **0.1.0** (now) | what is listed above |
| **0.2.0** | **Research phase**: inventory of every Frontly V1 feature from the editor code, the live editor and Frontly's documentation, published as a coverage page (supported / partial / gap / out of scope); cheap gaps closed on the way |
| **0.3.0** | the fundamental gaps chosen from that inventory (likely: users and access, navigation, data filtered by the signed-in user, the remaining action steps) |
| later | the tools registered below |
| **1.0.0** | every feature supported and verified, or explicitly out of scope; an agent builds a complete app (sign-in, list/detail/form, public form) from one prompt and it passes the phone and desktop test |

## Registered for later (not scheduled)

| Tool | Why |
|---|---|
| **Scaffolds** (`scaffold_crud`, `scaffold_quote_calculator`, `scaffold_dashboard`) | list + detail + form pages with navigation for a data source in one call |
| **Data source settings, complete** (refresh headers, relations, display columns) | column types are done; the rest is still in the editor |
| **Frontly DB tables** | apps that do not depend on a Google account; no `frontly_id` column surprises |
| **Navigation and access** (page order, hidden pages, default page, login, user groups) | done today with raw `update_app_settings` |
| **App lint** (`lint_app`) | whole-app audit: links to missing pages, unused data sources, blocks pointing at deleted sources, pages never tested on a phone |
| **Theme from a website** | extract colors and fonts from a URL into a theme file (done by hand so far) |
| **Catalog refresh** | detect a new editor bundle, regenerate the block catalog, show what changed |
| **Integration templates** | ready-made n8n workflow and Google Apps Script web app for e-mails, PDFs and stateless calculations |

## Frontly V2

Out of scope (decided 2026-12-12). V2 (`v2.frontly.ai`) is a separate product with its own editor and API, and its
development was left unfinished. Revisit only if Frontly completes V2 or announces the end of V1.

## Name

The repository stays **`frontly-v1-mcp`** (decided 2026-12-12): it says what it supports (V1 only) and how it is
mostly used (MCP).
