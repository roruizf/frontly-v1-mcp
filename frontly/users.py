"""Users and access for Frontly V1: app users, user groups, page access, user fields, sign-up settings.

Read from the editor bundle (main.6940c693.js) and verified on the demo app (see docs/PROGRESS.md):

- users: ``GET /admin_users_list/``, ``POST /admin_create_user/ {first_name, last_name, email, role, password,
  user_groups: {<app_id>: [group ids]}, <custom field>: value}`` -> ``{new_user}``, ``POST /admin_edit_user/
  {id, <changed keys>}``, ``DELETE /admin_delete_user/ {id}``, ``POST /client_user_magic_link/ {id}`` -> ``{link}``.
- groups: ``app.user_groups = [{id, name, defaultPage, conditions}]`` saved with ``POST /app_settings/``.
- page and block access: ``userGroups: [group ids]`` on the page or block (the editor panel calls the field
  ``userGroupPermissions``; the stored key is ``userGroups``).
- user fields: ``app.user_schema = [{id, name, type, options, defaultValue, includeInSignup, editableByUser}]``.
- sign-up: ``app.authentication`` (``enableSignup``, terms, public texts), ``default_user_group``,
  ``user_login_action`` / ``user_signup_action`` (``{steps: [...]}``).

Signing in as a test user: ``POST /client_login/ {email, password, domain: <sub>.frontly.ai}`` -> ``{token, user}``
(the live app's login form); the live app accepts that token as ``?magic=<token>``. The one-click login link
(``/client_user_magic_link/``) answers "This feature is not enabled" on some plans, and ``/admin_edit_user/``
ignores ``password``: a user's password can only be chosen when the user is created. Test users therefore get
``FRONTLY_TEST_USER_PASSWORD`` (env or .env) when it is set.

Runtime rule (bundle function ``ud``): an item (page, block, nav link) with groups is shown to a signed-in user
who is in one of them; a signed-out visitor never sees it; and a signed-in user **with no group at all sees
everything**. Give every end user a group when access matters.
"""
from __future__ import annotations

import copy
import os
import secrets
from typing import Any

ROLES_ALLOWED = {"user"}  # the tools only manage end users; owners and admins stay in the editor
FIELD_TYPES = {"Input", "Select", "DateTimePicker", "Switch"}
AUTH_KEYS = {
    "enableSignup", "forgotPasswordEmailContent", "requireTerms", "termsText", "termsLinkText", "termsLink",
    "loginHeader", "signupHeader", "emailLabel", "passwordLabel", "firstNameLabel", "lastNameLabel",
    "noAccountLink", "haveAccountLink", "forgotPasswordLink", "enterEmailPasswordReset",
    "sendPasswordResetEmail",
}
SIGNUP_KEYS = {"default_user_group", "user_login_action", "user_signup_action", "disable_login_default_page",
               "disable_signup_default_page"}


class UsersMixin:
    """Methods mixed into ``frontly.client.Frontly`` (they use its request/config/backup helpers)."""

    created_users: set

    # ------------------------------------------------------------- helpers
    def _app_settings(self, app_id: int) -> dict:
        return self.config(app_id, fresh=True).get("app") or {}

    def _groups(self, app_id: int) -> list[dict]:
        return list(self._app_settings(app_id).get("user_groups") or [])

    def group_ids(self, app_id: int, refs: list | None) -> list[int]:
        """Group ids from ids or names (case-insensitive)."""
        groups = self._groups(app_id)
        out = []
        for r in refs or []:
            g = next((g for g in groups if r == g.get("id") or str(r) == str(g.get("id"))
                      or str(r).strip().lower() == str(g.get("name", "")).strip().lower()), None)
            if g is None:
                from .client import FrontlyError
                raise FrontlyError(f"no user group {r!r}; groups: {[g.get('name') for g in groups]}")
            out.append(g["id"])
        return list(dict.fromkeys(out))

    def _page_ref(self, app_id: int, ref: Any) -> dict:
        from .client import FrontlyError
        for p in self.pages(app_id):
            if ref in (p.get("id"), p.get("route"), p.get("name"), str(p.get("id"))):
                return p
        raise FrontlyError(f"no page {ref!r} in app {app_id}")

    # --------------------------------------------------------------- users
    def list_users(self, app_id: int) -> list[dict]:
        """App users (the editor's Users page). Each user's groups for this app are shown by name."""
        names = {g.get("id"): g.get("name") for g in self._groups(app_id)}
        users = self.request("GET", "/admin_users_list/", app_id=app_id) or []
        out = []
        for u in users:
            ids = (u.get("user_groups") or {}).get(str(app_id)) or (u.get("user_groups") or {}).get(app_id) or []
            out.append({**{k: v for k, v in u.items() if k != "user_groups"},
                        "groups": [names.get(i, i) for i in ids]})
        return out

    def _user(self, app_id: int, user_id: Any) -> dict:
        """A user by id or e-mail."""
        from .client import FrontlyError
        u = next((u for u in self.request("GET", "/admin_users_list/", app_id=app_id) or []
                  if user_id in (u.get("id"), str(u.get("id")), u.get("email"))), None)
        if u is None:
            raise FrontlyError(f"user {user_id} is not a user of app {app_id}")
        return u

    def create_user(self, app_id: int, email: str, first_name: str = "", last_name: str = "",
                    groups: list | None = None, fields: dict | None = None, password: str | None = None,
                    dry_run: bool = False) -> dict:
        """Create an end user (role ``user``) with groups (names or ids) and custom user field values.

        Without a password, FRONTLY_TEST_USER_PASSWORD is used when set (so check_page can sign in as the user),
        otherwise a random one that is not returned. The password cannot be changed later through the API."""
        from .client import FrontlyError
        if "@" not in email:
            raise FrontlyError(f"invalid e-mail {email!r}")
        schema = {f.get("name") for f in self._app_settings(app_id).get("user_schema") or []}
        unknown = sorted(set(fields or {}) - schema)
        if unknown:
            raise FrontlyError(f"not custom user fields of the app: {unknown} (set_user_fields first)")
        body = {"first_name": first_name, "last_name": last_name, "email": email, "role": "user",
                "user_groups": {str(app_id): self.group_ids(app_id, groups)}, **(fields or {})}
        shown = dict(body)
        if dry_run:
            return {"dry_run": True, "would_create": shown}
        body["password"] = password or os.environ.get("FRONTLY_TEST_USER_PASSWORD") or secrets.token_urlsafe(18)
        r = self.request("POST", "/admin_create_user/", app_id=app_id, json_body=body)
        new = (r or {}).get("new_user") if isinstance(r, dict) else None
        if not isinstance(new, dict):
            raise FrontlyError(f"user not created: {r!r}")
        self.created_users.add(new.get("id"))
        return {"created": {k: v for k, v in new.items() if k != "password"}}

    def update_user(self, app_id: int, user_id: Any, first_name: str | None = None, last_name: str | None = None,
                    groups: list | None = None, fields: dict | None = None, dry_run: bool = False) -> dict:
        """Change an end user's name, groups in this app (replaced; other apps' groups kept) or custom fields.
        The password cannot be changed (the API ignores it)."""
        from .client import FrontlyError
        u = self._user(app_id, user_id)
        if u.get("role") != "user":
            raise FrontlyError(f"user {user_id} is {u.get('role')!r}: only end users are edited here")
        changes: dict[str, Any] = {}
        if first_name is not None:
            changes["first_name"] = first_name
        if last_name is not None:
            changes["last_name"] = last_name
        if groups is not None:
            ug = copy.deepcopy(u.get("user_groups") or {})
            ug[str(app_id)] = self.group_ids(app_id, groups)
            changes["user_groups"] = ug
        if fields:
            schema = {f.get("name") for f in self._app_settings(app_id).get("user_schema") or []}
            unknown = sorted(set(fields) - schema)
            if unknown:
                raise FrontlyError(f"not custom user fields of the app: {unknown}")
            changes.update(fields)
        diff = {k: {"from": u.get(k), "to": v} for k, v in changes.items() if u.get(k) != v}
        if dry_run or not diff:
            return {"dry_run": dry_run, "user": u.get("email"), "changes": diff}
        self.request("POST", "/admin_edit_user/", app_id=app_id, json_body={"id": u["id"], **changes})
        return {"saved": True, "user": u.get("email"), "changes": diff}

    def delete_user(self, app_id: int, user_id: int, confirm_email: str | None = None,
                    dry_run: bool = False) -> dict:
        """Delete an end user (irreversible). Only users created in this session, or with confirm_email equal to
        the user's e-mail (explicit approval from the owner). Owners and admins are never deleted here."""
        from .client import FrontlyError
        u = self._user(app_id, user_id)
        if u.get("role") != "user":
            raise FrontlyError(f"user {user_id} is {u.get('role')!r}: only end users can be deleted here")
        if user_id not in self.created_users and confirm_email != u.get("email"):
            raise FrontlyError(f"user {user_id} was not created in this session: pass confirm_email with the "
                               "user's exact e-mail (only with the owner's permission)")
        if dry_run:
            return {"dry_run": True, "would_delete": {"id": user_id, "email": u.get("email")}}
        self.request("DELETE", "/admin_delete_user/", app_id=app_id, json_body={"id": user_id})
        self.created_users.discard(user_id)
        return {"deleted": {"id": user_id, "email": u.get("email")}}

    def user_login_link(self, app_id: int, user_id: int) -> str:
        """One-click login link of an end user (the editor's "Get Login Link"). It signs in as that user: treat
        it like a password, do not log or publish it."""
        from .client import FrontlyError
        u = self._user(app_id, user_id)
        if u.get("role") != "user":
            raise FrontlyError("login links are only made for end users here")
        r = self.request("POST", "/client_user_magic_link/", app_id=app_id, json_body={"id": user_id},
                         read_like=True)
        link = (r or {}).get("link") if isinstance(r, dict) else None
        if not link:
            raise FrontlyError(f"no link returned: {r!r}")
        return link

    def user_session_url(self, app_id: int, user: Any, password: str | None = None) -> str:
        """URL that opens the live app signed in as an end user (id or e-mail): logs in with the password
        (default FRONTLY_TEST_USER_PASSWORD) through the live app's /client_login/, or falls back to the
        one-click login link. Contains a session token: never print or store it."""
        import httpx

        from .client import BASE_URL, FrontlyError
        u = self._user(app_id, user)
        if u.get("role") != "user":
            raise FrontlyError("only end users: the editor user is checked with signed_in=True")
        sub = (self.config(app_id).get("app") or {}).get("subdomain")
        password = password or os.environ.get("FRONTLY_TEST_USER_PASSWORD")
        if not password:
            return self.user_login_link(app_id, u["id"])
        self._guard_app(app_id)
        with httpx.Client(base_url=BASE_URL, timeout=30, transport=getattr(self.http, "_transport", None)) as h:
            r = h.post("/client_login/", json={"email": u["email"], "password": password,
                                               "domain": f"{sub}.frontly.ai", "custom_values": []})
        d = r.json() if r.content else {}
        if not isinstance(d, dict) or not d.get("token"):
            raise FrontlyError(f"login as {u['email']} failed: {(d or {}).get('error') if isinstance(d, dict) else d}"
                               " (users created before FRONTLY_TEST_USER_PASSWORD was set have another password)")
        return f"https://{sub}.frontly.ai/?magic={d['token']}"

    def _guard_app(self, app_id: int) -> None:
        """Signing in as a user is not a write, but it is limited to the allowed apps like one."""
        from .client import FrontlyError
        if self.allowed_apps is not None and app_id not in self.allowed_apps:
            raise FrontlyError(f"app {app_id} is not in FRONTLY_ALLOWED_APPS")

    # -------------------------------------------------------------- groups
    def set_user_groups(self, app_id: int, groups: list[dict], dry_run: bool = False) -> dict:
        """Define the app's user groups: ``[{"name", "defaultPage": page id/route/name, "conditions": [...]}]``.

        The list is the whole set: groups left out are removed (their ids stay on pages and users, which then
        ignore them). Existing groups keep their id (matched by name)."""
        from .client import FrontlyError
        old = self._groups(app_id)
        by_name = {str(g.get("name", "")).strip().lower(): g for g in old}
        next_id = max([int(g["id"]) for g in old if str(g.get("id", "")).isdigit()] + [0]) + 1
        new = []
        for g in groups:
            if not g.get("name"):
                raise FrontlyError(f"group without name: {g!r}")
            prev = by_name.get(str(g["name"]).strip().lower())
            item = {**(prev or {}), **{k: v for k, v in g.items() if k != "id"}}
            if prev is None:
                item["id"] = next_id
                next_id += 1
            if item.get("defaultPage") not in (None, ""):
                item["defaultPage"] = self._page_ref(app_id, item["defaultPage"])["id"]
            new.append(item)
        names = [g["name"].strip().lower() for g in new]
        if len(names) != len(set(names)):
            raise FrontlyError("duplicate group names")
        removed = [g.get("name") for g in old if str(g.get("name", "")).strip().lower() not in names]
        result = {"user_groups": new, "removed": removed}
        if dry_run or new == old:
            return {"dry_run": dry_run, **result}
        self.update_app_settings(app_id, {"user_groups": new})
        return {"saved": True, **result}

    def set_page_access(self, app_id: int, page: Any, groups: list | None, require_login: bool | None = None,
                        dry_run: bool = False) -> dict:
        """Limit a page to user groups (names or ids; [] or None = every signed-in user). Optionally set
        requireLogin. Saved with save_page (validation, backup, diff)."""
        pg = self.page(app_id, self._page_ref(app_id, page)["id"], fresh=True)
        ids = self.group_ids(app_id, groups)
        if ids:
            pg["userGroups"] = ids
        else:
            pg.pop("userGroups", None)
        pg.pop("userGroupPermissions", None)
        if require_login is not None:
            pg["requireLogin"] = require_login
        return self.save_page(app_id, pg, dry_run=dry_run)

    # --------------------------------------------------------- user fields
    def set_user_fields(self, app_id: int, fields: list[dict], dry_run: bool = False) -> dict:
        """Custom user fields: ``[{"name", "type": Input|Select|DateTimePicker|Switch, "options": [{label,
        value}], "defaultValue", "includeInSignup", "editableByUser"}]``. The list is the whole set."""
        from .client import FrontlyError
        old = list(self._app_settings(app_id).get("user_schema") or [])
        by_name = {f.get("name"): f for f in old}
        next_id = max([int(f["id"]) for f in old if str(f.get("id", "")).isdigit()] + [0]) + 1
        reserved = {"id", "first_name", "last_name", "email", "is_owner", "role", "user_groups", "user_group",
                    "app_id", "user_schema", "enabled_apps", "custom_data", "can_create_apps", "password",
                    "organization_id", "organization"}
        new = []
        for f in fields:
            name = f.get("name")
            if not name or name in reserved:
                raise FrontlyError(f"invalid user field name {name!r} (reserved: {sorted(reserved)})")
            t = f.get("type", "Input")
            if t not in FIELD_TYPES:
                raise FrontlyError(f"{name}: type must be one of {sorted(FIELD_TYPES)}")
            if t == "Select" and not f.get("options"):
                raise FrontlyError(f"{name}: a Select needs options")
            item = {**(by_name.get(name) or {}), **f, "type": t}
            if "id" not in item:
                item["id"] = next_id
                next_id += 1
            new.append(item)
        result = {"user_schema": new, "removed": [f.get("name") for f in old if f.get("name") not in
                                                  {x["name"] for x in new}]}
        if dry_run or new == old:
            return {"dry_run": dry_run, **result}
        self.update_app_settings(app_id, {"user_schema": new})
        return {"saved": True, **result}

    # ------------------------------------------------------------- sign-up
    def set_signup_settings(self, app_id: int, authentication: dict | None = None,
                            default_group: Any = None, login_action: list | None = None,
                            signup_action: list | None = None, dry_run: bool = False) -> dict:
        """Sign-up and login settings. ``authentication`` keys: enableSignup, requireTerms, termsText,
        termsLinkText, termsLink and the public texts (loginHeader, signupHeader, emailLabel...): merged into the
        current object. ``default_group``: group name/id for new sign-ups. ``login_action`` / ``signup_action``:
        list of action steps (full steps, as in page actions) run after login / sign-up."""
        from .client import FrontlyError
        app = self._app_settings(app_id)
        changes: dict[str, Any] = {}
        if authentication:
            bad = sorted(set(authentication) - AUTH_KEYS)
            if bad:
                raise FrontlyError(f"unknown authentication keys {bad}; known: {sorted(AUTH_KEYS)}")
            changes["authentication"] = {**(app.get("authentication") or {}), **authentication}
        if default_group is not None:
            changes["default_user_group"] = self.group_ids(app_id, [default_group])[0] if default_group else 0
        for key, steps in (("user_login_action", login_action), ("user_signup_action", signup_action)):
            if steps is not None:
                out, prev = [], None
                for i, s in enumerate(steps, start=1):
                    s = dict(s)
                    s.setdefault("id", i)
                    s.setdefault("parent", prev)
                    prev = s["id"]
                    out.append(s)
                changes[key] = {**(app.get(key) or {}), "steps": out}
        diff = {k: {"from": app.get(k), "to": v} for k, v in changes.items() if app.get(k) != v}
        if dry_run or not diff:
            return {"dry_run": dry_run, "changes": diff}
        self.update_app_settings(app_id, {k: changes[k] for k in diff})
        return {"saved": True, "changes": diff}
