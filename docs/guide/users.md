# Users and access

A Frontly V1 app can have its own **end users**: people who sign in to the published app (not to the editor).
With them come **user groups**, which decide who sees which page or block, **custom user fields**, and data
filtered by the signed-in user. Every tool here has a dry run and works on one app at a time.

The example below is live on the demo app (built by `tools/pages/demo_users.py`): a *My tasks* page for the
team, a *Team overview* page for managers, and fictional test users with `@example.com` addresses.

## The pieces

| Piece | Tool (MCP / CLI) | Stored as |
|---|---|---|
| Custom user fields | `set_user_fields` / `user-fields` | `app.user_schema` |
| User groups (+ default page per group) | `set_user_groups` / `user-groups` | `app.user_groups = [{id, name, defaultPage, conditions}]` |
| Page access by group | `set_page_access` / `page-access` | `page.userGroups = [group ids]` |
| Block access by group | `update_block(changes={"userGroups": [ids]})` | `block.userGroups` |
| Users | `list_users`, `create_user`, `update_user`, `delete_user` / `users`, `user-create`, ... | the app's user list |
| Login page texts, sign-up, default group, login / sign-up actions | `set_signup_settings` / `signup` | `app.authentication`, `default_user_group`, `user_login_action`, `user_signup_action` |
| Visit a page as a user | `check_page(as_user=...)` / `check-page --as-user` | – |

## Build it

```text
set_user_fields([{"name": "Team", "type": "Select",
                  "options": [{"label": "Design", "value": "Design"},
                              {"label": "Development", "value": "Development"}]}])
set_user_groups([{"name": "Team", "defaultPage": "my-tasks"},
                 {"name": "Managers", "defaultPage": "team-overview"}])
set_page_access("my-tasks", ["Team", "Managers"], require_login=True)
set_page_access("team-overview", ["Managers"], require_login=True)
create_user("omar.test@example.com", "Omar", "Test", groups=["Team"], fields={"Team": "Development"})
set_signup_settings(authentication={"loginHeader": "Sign in to the Northwind portal"}, default_group="Team")
```

Each call returns its dry run first; repeat it with `dry_run=False` to write. `set_user_groups` and
`set_user_fields` take the **whole list**: existing items keep their id (matched by name) and items left out are
removed. Pages take groups by name or id; `defaultPage` takes a page id, route or name.

## Data for the signed-in user

Inside pages, `{{ user.<field> }}` is the signed-in user: `id`, `email`, `first_name`, `last_name`,
`user_groups`, and every custom user field by its name. A hidden filter limits a block to the user's rows:

```json
{"componentId": "Table", "spreadsheet": 114985, "columns": ["Task", "Project", "Status", "Due"],
 "filters": {"Owner": "{{ user.first_name }}"}}
```

On the demo, Omar sees only the task whose `Owner` is *Omar*, and the greeting
`Hello {{ user.first_name }} ({{ user.Team || no team }})` shows *Hello Omar (Development)*.

## Who sees what (verified on the demo)

| Visitor | Page with groups | Page without groups |
|---|---|---|
| Signed out | sent to `/login` (with `requireLogin`); without it the bundle hides the page too (not checked live) | shown |
| Signed in, in one of the page's groups | shown, and listed in the navigation | shown |
| Signed in, in other groups only | the URL shows the app's first page instead; hidden from the navigation | shown |
| Signed in, **in no group at all** | **shown** | shown |

> [!WARNING]
> **A signed-in user with no group sees every page**, including pages restricted to a group (the editor's
> runtime skips the group check when the user has none). Give every end user a group when access matters: set
> a default group for sign-ups (`set_signup_settings(default_group=...)`) and pass `groups` to `create_user`.

Groups can also have **conditions** (`[{value1, operator, value2}]`, the same shape as display conditions): a
user is then in the group whenever the conditions pass, for example on a custom user field changed by an
`UPDATE_USER` step.

## Test as a user

```text
check_page(<page id>, as_user="omar.test@example.com",
           expect=["Access review"], absent=["Checkout flow"])
```

`as_user` signs in through the live app's own login (`/client_login/`) with the password in
`FRONTLY_TEST_USER_PASSWORD` (environment or `.env`), then opens the page on desktop and phone. `absent` lists
texts that must **not** be visible: another user's rows, a page that group must not see. Signing in sends the
user to their group's default page; `check_page` then opens the requested page again, still signed in.

> [!IMPORTANT]
> Set `FRONTLY_TEST_USER_PASSWORD` **before** creating test users: `create_user` gives them that password, and
> the API cannot change a password later (`/admin_edit_user/` ignores it). Without it, a test user gets a random
> password and can only be reached with the one-click login link, which some plans do not have ("This feature is
> not enabled").

The one-click login link (`user_login_link`) signs in as the user: treat it like a password.

## Limits of the tools

- Only **end users** (role `user`) are created, edited or deleted. Owners and admins stay in the editor.
- `delete_user` deletes only users created in the same session, or with `confirm_email` equal to the user's
  e-mail and the owner's approval.
- `list_users` returns personal data. Keep it out of public files; test users use invented names and
  `@example.com` addresses.
- Users belong to the app they were created in (`app_id`); their groups are stored per app.
- New users come back with `can_create_apps: true`; it has no effect on end users, who cannot open the editor.
