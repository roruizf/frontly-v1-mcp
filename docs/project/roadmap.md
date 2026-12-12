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
| *(unreleased)* | **Phase 10, research** (done 2026-12-12): every Frontly V1 feature inventoried on the [coverage page](../reference/coverage.md); cheap gaps closed on the way |
| **0.2.0** | **Phase 11** (scope chosen by Roberto 2026-12-12): (1) users and access: sign-up and login settings, user groups, page access by group, user fields, test users with their login link, data filtered by the signed-in user; (2) display conditions and record permissions, as shorthand and validator rules; (3) data relations and refreshing data source headers; (4) a custom blocks tool, for modals and detail views; (5) `scaffold_crud`: list, detail, form and navigation in one call, built on 2–4; (6) translations of the public texts |
| **0.3.0** | the rest of the Phase 10 proposal, listed below under "Pending after 0.2.0" |
| later | the tools registered below |
| **1.0.0** | every feature supported and verified, or explicitly out of scope; an agent builds a complete app (sign-in, list/detail/form, public form) from one prompt and it passes the phone and desktop test |

## Pending after 0.2.0 (from the Phase 10 proposal, ranked by need)

| # | Gap | Effort | Risk |
|---|---|---|---|
| 7 | Custom variables and content library | low | low |
| 8 | Navigation sections and custom links, default page, logo and favicon | low | low |
| 9 | Read the app's error log (useful for tests) | low | none |
| 10 | Frontly DB tables | medium | medium: beta, operation limits |
| 11 | Steps that send things out (`EMAIL`, `WEBHOOK`, `OPEN_AI`), tested against a test target | low | low–medium: they really send |
| 12 | Users table from a data source (`users_sheet_config`) and profile editing settings | low | low |
| 13 | Inputs of reusable custom blocks (`{{ input.x }}`) and custom detail views (`recordClickAction: custom`) | medium | low |
| – | Map, Chart2 grouping, Chatbot (did not work on the demo) | unknown | low |

## Registered for later (not scheduled)

| Tool | Why |
|---|---|
| **Scaffolds** (`scaffold_quote_calculator`, `scaffold_dashboard`) | `scaffold_crud` moved to 0.2.0 |
| **Data source settings, complete** (display columns) | relations and header refresh moved to 0.2.0 |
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
