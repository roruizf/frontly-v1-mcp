# Coverage of Frontly V1

What Frontly V1 can do, and how much of it this project understands, exposes as a tool and has checked on a live app.
Built in Phase 10 (2026-12-12) from three sources:

- **bundle**: the V1 editor bundle `main.6940c693.js` (the property panels, the action runner and the template
  resolver). A symbol name such as `K0r` is the minified component of that settings panel.
- **help**: Frontly's help center, collection *Frontly V1*. `A/<id>` is
  `https://help.frontly.ai/en/articles/<id>`.
- **live**: the demo app (35173, `frontly-mcp-demo.frontly.ai`), mainly its `gallery-*` pages
  ([Gallery](../examples/gallery.md)).

**Status:**

- **supported**: a tool does it and it was verified live.
- **partial**: it can be done (often with a raw tool such as `update_app_settings` or a full page JSON), or it is
  documented but not verified, or it works with a known limit.
- **gap**: needed by real apps and not covered yet.
- **out of scope**: left out on purpose.

"Verified" dates are 2026-12-12 on app 35173 unless noted.

## Summary

| Area | Rows | Supported | Partial | Gap | Out of scope |
|---|---|---|---|---|---|
| App settings and navigation | 17 | 7 | 5 | 4 | 1 |
| Users and access | 12 | 9 | 1 | 2 | 0 |
| Data sources | 14 | 7 | 3 | 2 | 2 |
| Blocks (34 types in 31 rows) | 31 | 25 | 4 | 2 | 0 |
| Action steps | 25 | 14 | 11 | 0 | 0 |
| Templating and logic | 10 | 8 | 1 | 1 | 0 |
| Integrations | 7 | 0 | 3 | 1 | 3 |
| Styling and mobile | 5 | 3 | 2 | 0 | 0 |
| Publishing | 5 | 3 | 1 | 0 | 1 |
| **Total** | **126** | **76** | **31** | **12** | **7** |

Plan limits are described at the end.

## App settings and navigation

The editor's Settings page has 15 sections (bundle: option list with `general`, `navigation`, `styling`,
`signupSettings`, `userGroups`, `customFields`, `editProfile`, `translations`, `domains`, `integrations`,
`customVariables`, `customBlocks`, `contentLibrary`, `errors`, `api`). All of them save through
`POST /app_settings/` with only the changed keys.

| Feature | Source | Understood | Tool | Verified live | Status |
|---|---|---|---|---|---|
| App name, subdomain, support e-mail | bundle `Z0r`; help A/8328458 | [API](../API.md) | `update_app_settings` | – | partial |
| Default page (`default_page`) | bundle `Z0r`; help A/7982160 | here | `update_app_settings` | – | partial |
| Date format (`date_format.inputDate/inputTime`) | bundle `Z0r`; help A/8307649 | [Data](../guide/data.md) | `update_app_settings` | yes (demo setup) | supported |
| Navigation type header / sidebar | bundle `G0r`; help A/8008379 | here | `set_navigation(nav_type=)` | header only | supported |
| Page order and pages hidden from the navigation | bundle `G0r` (`navigation.pageOrder`) | here | `set_navigation` | yes: gallery pages hidden, order set | supported |
| Navigation sections and custom links | bundle `G0r` (`sections`, `customLinks`) | here | `update_app_settings` (raw) | – | gap |
| Navigation colors, logo, border, shadow | bundle `G0r` | [Themes](../guide/themes.md) | `update_app_settings`, themes | colors yes | supported |
| Logo, favicon, Frontly badge (`hide_branding`) | bundle `K0r`; help A/8328458 | here | `update_app_settings` | – | partial |
| SEO description and image | app keys `seo_description`, `seo_image`; help A/8328458 says "don't yet work fully" | here | `update_app_settings` | – | partial |
| Custom domain | bundle `N0r`, `/domains/`; help A/8282996 | here | – | – | out of scope (needs DNS) |
| Translations of public texts | bundle `e2r` (`app.translations`, 112 keys); help A/9124304 | [Translations](../guide/translations.md) | `list_translations`, `set_translations` | yes: validation message, search box, no-results text | supported |
| Content library (`{{ content.key }}`) | bundle `O0r`, `/content/`; help A/9875740 | [Templating](templating.md) | – | – | gap |
| Custom variables (`{{ custom.key }}`) | bundle `R0r` (`app.custom_variables`); help A/8797034 | [Templating](templating.md) | – | – | gap |
| Custom blocks (standard, reusable, repeating; modal content) | bundle `/custom_blocks/` (POST `{config}`, PATCH, DELETE, duplicate); help A/9302501, A/9341549 | [Building pages](../guide/building-pages.md#custom-blocks) | `create_custom_block`, `update_custom_block`, `list_custom_blocks`, `delete_custom_block`; compose `custom_block`, `{"modal": ...}` | yes: modal content, repeating cards, update; inputs of reusable blocks not covered | supported |
| CRUD pages for a data source (list, detail, form, navigation) | built from Table, InfoList, Form, `NAVIGATE` with `urlParams`, `GOOGLE` delete | [Building pages](../guide/building-pages.md#a-whole-crud-in-one-call-scaffold_crud) | `scaffold_crud` | yes: Clients for Managers, create/edit/delete as a user | supported |
| Full-screen forms (`/forms/`) | bundle `/forms/`; help A/8809733 | key only | – | – | gap |
| Custom JavaScript (`app.custom_javascript`) | app key; org flag `allow_custom_javascript` | here | `update_app_settings` | – | partial |

## Users and access

| Feature | Source | Understood | Tool | Verified live | Status |
|---|---|---|---|---|---|
| Page `requireLogin` | page props; help A/7971488 | [Building pages](../guide/building-pages.md) | `save_page`, `compose_page` | yes | supported |
| Enable sign-up (`authentication.enableSignup`), default user group, login page texts | bundle `K0r`, `X0r` | [Users](../guide/users.md) | `set_signup_settings` | login header and default group set; header shown on `/login` | supported |
| Login and sign-up action chains (`user_login_action`, `user_signup_action`) | bundle `K0r`; help A/8534250 | [Users](../guide/users.md) | `set_signup_settings(login_action=, signup_action=)` | – (saved shape tested offline) | partial |
| User groups (`app.user_groups`, default page per group, conditions) | bundle `n2r`, runtime `ud`; help A/7982162 | [Users](../guide/users.md) | `set_user_groups` | yes: Team, Managers | supported |
| Page and block access by group (stored `userGroups`; the panel calls it `userGroupPermissions`) | bundle page panel, runtime `ud`; help A/7982162 | [Users](../guide/users.md) | `set_page_access`, `update_block`; validator | yes: as a Team, Managers and group-less user | supported |
| Custom user fields (`user_schema`) | bundle `F0r`; help A/8768132 | [Users](../guide/users.md) | `set_user_fields`, `create_user(fields=)` | yes: `{{ user.Team }}` shown | supported |
| Users table from a data source (`users_sheet_config`) | bundle; help A/8768132 | here | – | – | gap |
| Profile editing (`enable_edit_profile`, `users_sheet_edit_profile_fields`) | bundle `P0r`; help A/8938381 | here | – | – | gap |
| App users: list, create, edit, delete | bundle `lKr`: `/admin_users_list/`, `/admin_create_user/`, `/admin_edit_user/`, `/admin_delete_user/` | [Users](../guide/users.md) | `list_users`, `create_user`, `update_user`, `delete_user` (end users only) | list, create, edit yes; delete offline only | supported |
| Sign in as a user (test) / login link | `/client_login/` (live login form), `/client_user_magic_link/ {id}` | [Users](../guide/users.md) | `check_page(as_user=)`, `user_login_link` | login yes; the link answers "This feature is not enabled" on the demo's plan | supported |
| Data filtered by the signed-in user (hidden filter `{{ user.<field> }}`) | help A/7971258 | [Users](../guide/users.md) | `filters` shorthand | yes: Omar sees only his task | supported |
| Record permissions (create / edit / delete, conditional) | bundle detail view; help A/8589605 | [Conditions](../guide/conditions.md) | `permissions` shorthand; validator (open edit/delete on public pages, `record.` in conditions) | yes: read-only detail for signed-out visitors; edit by `{{ user.Team }}`; `{{ record.x }}` is empty there | supported |

## Data sources

| Feature | Source | Understood | Tool | Verified live | Status |
|---|---|---|---|---|---|
| Google Sheets: connect tabs | `/sheet_management/`, `/import_tabs/`; help A/8049487 | [Data](../guide/data.md) | `connect_google_sheet` | yes | supported |
| Column types and select options (`field_data`) | help A/9948879 | [Fields](../guide/fields.md) | `set_column_types` | yes | supported |
| Allow public access | help A/8260631 | [Data](../guide/data.md) | `set_data_source_options` | yes | supported |
| Rows: list, get, create, update, delete | `/google_sheets/` | [Data](../guide/data.md) | row tools | yes | supported |
| Quote sheets (write inputs, read results) | `UPDATE_AND_RETREIVE` | [Quote calculator](../examples/quote-calculator.md) | `quote` | yes | supported |
| Data-source hidden filters (`hidden_filters`) | help A/7971258 | here | `set_data_source_options` (raw) | – | partial |
| Relations (`app.data_relations`, `{{ record.child__parent }}`) | bundle `V2r`, `dd`; help A/8022597 | [Data](../guide/data.md#relations-between-data-sources) | `set_relations`, `list_relations`; `columns` shorthand; validator | yes: Tasks → Projects, `Project__Client` on the public Tasks page | supported |
| Refresh headers after the sheet changes | bundle "Refresh Fields" (`GET_ALL` + `refresh_object`); help A/9948879 | [Data](../guide/data.md#when-the-sheets-columns-change) | `refresh_fields` | yes: column added, added switched off, removed; types kept | supported |
| Frontly DB tables | `/add_frontly_db/`, `/copy_sheet_to_frontly_db/`; help A/10459666 (beta) | endpoint names | – | – | gap |
| Supabase tables | `/import_supabase_table/`; help A/9204531 | endpoint names | – | – | partial (can be read once connected in the editor) |
| Airtable | `/airtable/*`; help A/9868906 (beta, no relations) | endpoint names | – | – | out of scope |
| AI / smart fields (`smart_fields`) | bundle only; not in help | key only | – | – | partial (unknown) |
| Frontly DB records API, Users API | help A/10468043, A/8436877 | – | – | – | out of scope (row data is covered by the row tools) |
| Generic REST source | not in bundle or help | – | – | – | gap in Frontly itself: use `WEBHOOK` |

## Blocks

All 34 block types of the editor panel have a live example on the demo app; their reference pages in the
[block catalog](../blocks/README.md) show it.

| Block | Page | Verified live | Status / note |
|---|---|---|---|
| Table | projects | yes | supported |
| Stat | projects | yes | supported |
| Chart | projects | yes | supported |
| Form | request | yes, with validation | supported |
| QuoteCalculator | quote | yes, priced and saved | supported |
| RichText | all | yes | supported |
| Text | gallery-content | yes, markdown | supported |
| Image | gallery-content | yes | supported |
| Video | gallery-content | yes (YouTube) | supported |
| Iframe | gallery-content | yes | supported |
| Icon | gallery-content | yes, click action | supported |
| Button | gallery-content | yes, click action | supported |
| Menu | gallery-content | yes, item click | supported: `items[].clickAction` is a page action id |
| TextButtonRow | gallery-content | yes | supported: the button text is the **action's label** |
| Progress | gallery-content | yes | supported |
| Placeholder | gallery-content | yes | supported |
| Row | everywhere | yes | supported |
| Column | gallery-layout | yes | supported |
| Layout | gallery-layout | renders, slots empty | partial: how children fill the preset slots is not known |
| Grid | gallery-data | yes, badges and pages | supported |
| Kanban | gallery-data | yes, 4 columns | supported |
| Calendar | gallery-data | yes, multi-day events | supported |
| Timeline | gallery-data | yes | supported |
| InfoList | gallery-data | yes, fixed row id | supported |
| Chart2 | gallery-data | bars render, `groupByField` not applied | partial |
| Map | gallery-data | "didn't load Google Maps correctly" | gap: needs latitude/longitude columns, and the map failed to load on the demo |
| Input, Select, TextArea, Switch (standalone) | gallery-inputs | yes, read with `{{ form.<key> }}` | supported |
| AIBlock | gallery-ai | renders | partial: needs the app's AI key to answer |
| SmartBlock | gallery-ai | renders | partial: same |
| Chatbot | gallery-ai | `/chatbot/create_ai_thread/` returns 404 | gap: needs AI settings |
| Custom | team-overview | yes, repeating "Task card" | supported: places a reusable or repeating custom block (`customBlock: id`); see [custom blocks](../guide/building-pages.md#custom-blocks) |

## Action steps

25 step types (the catalog had 24: `OPEN_AI` was missing and `GOOGLE`'s fields were not extracted; both fixed).
Client-side steps were clicked by a browser on `gallery-actions`; steps that send e-mail, call external services
or change the user are on `gallery-integrations` (login required) and were saved but not run.

| Step | Verified live | Status / note |
|---|---|---|
| NOTIFICATION | yes | supported |
| NAVIGATE (page, params, URL) | page + params yes; URL saved | supported |
| GOOGLE (Data Source Request: get / create / edit / delete) | get yes (`{{ step.1.Client }}`), create yes (quote) | supported |
| LOCAL_STATE | yes, `{{ localState.n.increment.1 }}` | supported |
| LOGIC (add to / remove from a comma-separated list) | yes, output `{{ step.N }}` | supported |
| COPY_TO_CLIPBOARD | yes | supported |
| SET_COOKIE | yes, read with `{{ cookies.<key> }}` | supported |
| TIME_DELAY | yes | supported |
| SPINNER | yes | supported |
| JAVASCRIPT | yes, `return` value is `{{ step.N }}` | supported |
| CSV_DOWNLOAD | yes | supported: exports every column of the source, not only the table's |
| MODAL | yes | supported: shows a **custom block** (`blockId`) |
| FORM_VALUES | yes | supported: needs `blocks` (ids of the inputs or form) |
| FORM_VALIDATION | yes | supported |
| REFRESH_BLOCKS | ran, no visible change | partial |
| CUSTOM_VARIABLE | saved | partial: needs custom variables (gap above) |
| EMAIL | saved | partial: sends through Frontly or Mailgun |
| WEBHOOK | saved | partial |
| ZAPIER | saved | partial: hidden in the editor unless `show_zapier_action` |
| MAKE | saved | partial: needs a Make connection |
| OPEN_AI (AI Request) | saved | partial: needs an AI key or credits |
| AI_GENERATE_RECORDS | saved | partial: same |
| WEB_SCRAPER | saved | partial |
| UPDATE_USER | saved | partial: needs users (gap above) |
| LOGOUT | saved | partial |

Every step also takes `conditions` (run conditions). Outputs: `{{ step.N }}` or `{{ step.N.<field> }}`, N being
the step's position (legacy name `actionSteps`).

## Templating and logic

Details and gotchas in [Templating](templating.md).

| Feature | Source | Verified live | Status |
|---|---|---|---|
| `{{ record.x }}`, `{{ detail.x }}`, `{{ form.x }}` | bundle template resolver | form yes | supported |
| `{{ params.x }}` (URL params) | bundle; help A/8143698 | yes (NAVIGATE params) | supported |
| `{{ localState.x }}`, `.increment.N` / `.decrement.N` | bundle | yes | supported |
| `{{ step.N... }}` | bundle | yes | supported |
| `{{ cookies.x }}`, `{{ time.now }}`, `{{ time.today }}` | bundle; help A/8437663 | yes | supported |
| `{{ x \|\| fallback }}` | bundle regex | yes | supported |
| `{{ user.x }}`, `{{ user.user_group_names }}` | bundle | yes (`first_name`, custom field) | supported |
| `{{ spreadsheets.<id>.<cell> }}`, `{{ block.<id>... }}`, `{{ row_count }}`, `{{ windowWidth }}`, `{{ env.x }}` | bundle; help A/11083720 | – | partial |
| `{{ content.x }}`, `{{ custom.x }}` | bundle | – | gap (need content library / custom variables) |
| Display conditions and operators (pages, blocks, fields, steps) | bundle `VF`, `id`; help A/8328474, A/7974066 | block yes (`show_if` on `{{ user.Team }}`); fields, steps offline | supported: [Conditions](../guide/conditions.md), `show_if` / `run_if`, validator |

## Integrations

| Feature | Source | Status |
|---|---|---|
| AI keys (OpenAI, OpenRouter) | bundle `W0r`; help A/8130024 | out of scope: secrets stay in the editor |
| Mailgun (branded e-mail) | bundle `W0r`; help A/9467231 | out of scope: secret |
| Make connection, Zapier | bundle `W0r` | out of scope: secret; steps are partial |
| Webhooks and realtime webhook replies | help A/10127478, A/9029137 | partial |
| Cloudinary (image uploads) | bundle `cloudinary_*`; help A/9451095 | partial (unknown) |
| Stripe / payments | help A/8049486: none built in | partial: through Make/Zapier/webhooks |
| Error log (`/errors/`) | bundle `j0r` | gap: cheap read tool, useful for testing |

## Styling and mobile

| Feature | Status |
|---|---|
| App styling (`app.styling`, `primary_color`) | supported (themes, verified) |
| Page and block `customCss` | supported (themes, verified) |
| Auth page colors (`authBgColorPrimary`...) | partial (`update_app_settings`) |
| Phone layout (Row wrapping, fill remaining space) | supported: `check_page` checks desktop and phone |
| Dark theme (`styling.theme = dark`) | partial |

## Publishing

| Feature | Status |
|---|---|
| Page `published`, `requireLogin` | supported |
| Public data needs `allow_public_access` | supported (validator warns) |
| App `published` flag | partial: the demo app shows `published: false` and its public pages still work |
| Subdomain (`<sub>.frontly.ai`) | supported (`create_app`) |
| Custom domain | out of scope |

## Plan limits

Partial (help A/11115137, A/8049486, the AppSumo listing): lifetime (AppSumo) tiers have no operation limits on
Google Sheets or Supabase, but do on Frontly DB; custom blocks and the AI block need the higher tiers or a
subscription; AI requests use credits unless the app has its own key. Sheets slow down past about 5,000 rows.
