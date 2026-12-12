# Frontly V1 internal API (unofficial)

Obtained by reverse engineering the `app.frontly.ai` editor (HAR from 2026-12-12 + bundle `static/js/main.6940c693.js`).
**It is not public**: it may change without notice. If something stops working, capture a new HAR and compare.

## Base and authentication

| | |
|---|---|
| Base URL | `https://frontly-ai-api-976633662753.us-central1.run.app` |
| Header | `Authorization: Token <accessToken>` |
| Token | `accessToken` cookie on `app.frontly.ai` (DevTools → Application → Cookies). It is the session token: it stops working when you log out |
| Query params | every editor call adds `?app_id=<active app id>&domain=app.frontly.ai` |
| Content-Type | `application/json` |

In the JS: `J0 = axios.create({baseURL: X0, timeout: 2e4})` with an interceptor that sets
`Authorization: "Token " + Cookies.get("accessToken")` and `params = {app_id: localStorage.appId, domain}`.
A 401 triggers logout (clears the cookie and `appId`).

## Encrypted responses

`GET /config/` (and the response of `POST /create_app/`) return a **JSON string** that is
`base64(AES-256-ECB(PKCS7(json)))` with the bundle's fixed key:

```
1aeb3b4c0fe74e6b4ef85ebdd463f75ffcf9dc3c51871510e89b2b67d52e3270
```

Equivalent with openssl:
```bash
base64 -d cfg.b64 | openssl enc -d -aes-256-ecb -K 1aeb3b4c...3270
```
`frontly.client.decrypt()` does it in Python.

## App config — `GET /config/?app_id=X`

Keys: `pages`, `forms`, `user`, `organization`, `spreadsheets`, `apps`, `custom_blocks`,
`content_library`, `app`, `subdomain`.

- `pages[]`: full pages (see `BLOCKS.md`). Deleted ones have `deleted_at`.
- `spreadsheets[]`: data sources. Fields: `id`, `title`, `service` (`google`, `frontly_db`, `supabase`...),
  `spreadsheet_id`, `tab_name`, `headers`, `field_data`, `data` (rows), `hidden_filters`...
- `app`: settings (styling, navigation, primary_color, user_groups, custom_javascript, integrations...).
  **Careful:** integration keys live here (Mailgun, OpenAI, Supabase...). Do not share backups.
- `apps[]`: all apps in the account.

## Endpoints verified against real Frontly (2026-12-12, on a test app)

| Method | Path | Body | Response / notes |
|---|---|---|---|
| GET | `/config/` | – | encrypted; decryption OK. Also includes `apps[]` (12 apps) |
| POST | `/page/` | full page | `{}`. Replaces the page; what is stored is identical to what was sent. It is the **Save** button |
| POST | `/create_page/` | `{name, route}` | new page `{id, app, name, route, newLayoutSystem: true, customCss, published, requireLogin}` (no `blocks`) |
| POST | `/duplicate_page/` | `{id}` | new page: name `"<name> Copy"`, route `"<route>-1"` |
| GET | `/page_history/?id=<page_id>` | – | `[{id, date}]`, most recent first. Each `POST /page/` creates a version. The editor says "last 3 days" |
| POST | `/page_history/` | `{version_id, page_id}` | `{new_page}`: does **not** overwrite; creates another page `"<name> (Restored from V<id>)"`, route `"<route>-2"` |
| DELETE | `/page/` | `{id}` | `{}`. Verified 2026-12-12 on agent pages 100859–100861: the page disappears from `/config/` entirely (no `deleted_at`), so it is a hard delete as far as the API shows. `client.delete_page` only deletes pages created in the session or with `confirm_name` |
| POST | `/app_settings/` | **only the fields that change**, e.g. `{primary_color}` | `{}`. Tested: does not touch `navigation` or `styling`. The editor sends one object per section (`{styling:{...}}`, `{user_schema}`, `dataPolicy`). A key is replaced whole: send the full `navigation` object |
| POST | `/app_settings/` `{navigation}` | `navigation.pageOrder = [{value: page_id, label, hidePage, section}]` | Verified 2026-12-12: the live app orders and hides pages from it at once. The editor panel shows it as `pageOptions`, which the live app ignores. `set_navigation` |
| GET | `/admin_users_list/` | – | the app's users `[{id, email, first_name, last_name, role, app_id, user_groups: {<app_id>: [group ids]}, <custom fields>...}]` (verified 2026-12-12) |
| POST | `/admin_create_user/` | `{first_name, last_name, email, role: "user", password, user_groups: {<app_id>: [ids]}, <custom field>: value}` | `{new_user}` (or `{error}`); the user gets `app_id` of the request |
| POST | `/admin_edit_user/` | `{id, <changed keys>}` | `{}`. Names, groups and custom fields change; **`password` is ignored** |
| DELETE | `/admin_delete_user/` | `{id}` | irreversible (read from the bundle; tested offline only) |
| POST | `/client_user_magic_link/` | `{id}` | `{link}`; on the demo's plan `400 {"error": "This feature is not enabled"}` |
| POST | `/client_login/` | `{email, password, domain: "<sub>.frontly.ai", custom_values: []}`, no `Authorization` | `{token, user, ...}` or `{error: "Invalid email or password"}`. The live app accepts the token as `?magic=<token>` (verified 2026-12-12) |
| POST | `/app_settings/` `{user_groups}`, `{user_schema}`, `{authentication, default_user_group, user_login_action, user_signup_action}` | see [Users and access](guide/users.md) | verified 2026-12-12. Pages and blocks store their groups as `userGroups: [ids]` (saved with `POST /page/`) |
| POST | `/app_settings/` `{translations}` | `{<key>: <text>}`, the whole set (keys: Settings › Translations) | `{}` (verified 2026-12-12: the live app shows the texts) |
| POST | `/app_settings/` `{data_relations}` | `[{id, sheet1 (parent), column1, sheet2 (child), column2, display_column, relationId}]`, the whole list | `{}` (verified 2026-12-12). The child gets columns `<relationId or column2>__<parent column>` |
| POST | `/google_sheets/` `GET_ALL` + `refresh_object: {auto_detect_types, disable_new_fields}` | "Refresh Fields" | updates `headers` and `field_data` (verified 2026-12-12). A plain `GET_ALL` already updates `headers` |
| POST | `/custom_blocks/` | `{config: {name, description, reusable, repeating, blocks, actions}}` | the new custom block with its `id` (verified 2026-12-12: standard for `MODAL`, repeating placed as `{componentId: Custom, customBlock}`). `PATCH /custom_blocks/<id>/` saves `{...block, blocks, actions}` (verified); `DELETE /custom_blocks/<id>/` and `POST /custom_blocks/duplicate/<id>/` read from the bundle |

## Endpoints read from the JS, untested

| Method | Path | Body / params |
|---|---|---|
| POST | `/sheet_management/` | Add Google Sheet: `{title, spreadsheet_id}` → `{tabs:[{tab_id, spreadsheet_id, ...}]}` or `{error}`. Save changes to a data source: the **full data source object** |
| POST | `/import_tabs/` | `{tabs:[tabs chosen from the previous response]}` → `{spreadsheets:[...]}` (new data sources). Verified 2026-12-12: each tab gets a `frontly_id` column inserted at A (cells shift right). Needs the app to have Google credentials (`google_sheets_connected`), which are per app and only copied at `/create_app/` with `copy_data_integrations` |
| POST | `/copy_page/` | copy a page to another app |
| GET/PATCH | `/errors/` | the app's error log |
| POST | `/page_permission_changes/` | `{<page id>: [group ids]}`: the Settings › User Groups page panel (the tools save `userGroups` on the page instead) |
| POST | `/create_app/` | `{name, subdomain, copy_data_integrations, ai_prompt?}` (AI: 10–8000 chars, 120 s timeout) → encrypted |
| POST | `/copy_app/` | `{app_id, service, action:"duplicate"|"template", install_location}` |
| DELETE | `/app_settings/` | `{id}` — **deletes the app** |
| DELETE | `/sheet_management/` | delete data source |
| POST | `/google_sheets/` (`/google_sheets_anonymous/` without login) | row ops `{spreadsheet_id: <data source id>, method, domain: <subdomain>.frontly.ai, ...}`: `CREATE_ROW {values}`, `UPDATE_ROW {row_id, row_id_column, values}`, `CREATE_MULTIPLE_ROWS {rows}`, `UPDATE_AND_RETREIVE {updates:{cell:value}, results:[cells]}` → `{cell: formatted value}` (QuoteCalculator; verified 2026-12-12) |
| POST | `/add_frontly_db/`, `/copy_sheet_to_frontly_db/`, `/import_frontly_db_records/`, `/import_supabase_table/` | data |
| GET/POST/PATCH/DELETE | `/actions/` | reusable saved actions |
| GET/POST/DELETE | `/forms/` (full-screen forms), `/content/` (content library) | |
| POST | `/ai_block_action/`, `/ai_block_action_new/`, `/save_block_generation/`, `/openai_action/` | block AI |
| GET/POST | `/make_scenarios/`, `/webhook/` | integrations |
| POST | `/domains/` | custom domains |

Full extracted list: see `grep -oE '(get|post|put|patch|delete)\("/[a-z0-9_/-]*' main.js`.

## Recommendations

1. Back up (`frontly backup-all`) before any experiment.
2. Test new endpoints in the demo app (`app_id=35173`).
3. For a new endpoint: perform the action in the editor with DevTools open and copy the request
   (right-click → Copy → Copy as cURL). That gives you the exact body.
