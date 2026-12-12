# Pendientes — frontly-v1-mcp

Pending items about the tool only. Items about real apps live in the private repo.

| Pendiente | Para qué (marco) | Quién (Roberto / agente / tercero) | Fecha | Origen (sesión o archivo) | Upbase |
|---|---|---|---|---|---|
| Review the public repo and docs site (https://github.com/roruizf/frontly-v1-mcp, https://roruizf.github.io/frontly-v1-mcp/): wording, MIT license, what is public | Public release of frontly-v1-mcp | Roberto | revisar el 2026-12-14 | session 2026-12-12 publish | |
| **Decision (Roberto):** release v0.2.0 (Phase 11 item 7): version bump, changelog date, tag `v0.2.0`; items 1–6 are done (commits `48d693d`…`9786529`) | Close the fundamental gaps → v0.2.0 | Roberto | revisar el 2026-12-14 | docs/PROGRESS.md 2026-12-12 Phase 11 | |
| **Decision (Roberto):** delete or keep the demo test users Sofia Demo, Lucas Demo, Elena Ward, Nora Nogroup (they have random passwords: they cannot sign in; deleting is irreversible) | Clean demo app | Roberto | revisar el 2026-12-14 | docs/PROGRESS.md 2026-12-12 Phase 11.1 | |
| Put `FRONTLY_TEST_USER_PASSWORD` in `.env` (value given in the session; needed by `check_page --as-user`) | Repeatable live checks as a user | Roberto | revisar el 2026-12-14 | docs/PROGRESS.md 2026-12-12 Phase 11.1 | |
| **Decision (Roberto):** push the unpushed commits (`acde5e1`, the Phase 11 scope commit and Phase 11.1–11.6) to the public GitHub repo | Public release of frontly-v1-mcp | Roberto | revisar el 2026-12-14 | session 2026-12-12 Phase 10 | |
| Fix the demo sheet's Clients `Phone` column (`#ERROR!`: values starting with `+` read as formulas; store them as text) | Clean demo data for the docs | agente | revisar el 2026-12-16 | docs/PROGRESS.md 2026-12-12 Phase 10 | |
