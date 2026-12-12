# Installation

## Requirements

- Python 3.10 or newer. On Linux/WSL the system Python can be older: [`uv`](https://docs.astral.sh/uv/) installs
  a recent one for the project.
- A Frontly account with access to the V1 editor (`app.frontly.ai`).
- Optional: Google Chrome or Playwright's Chromium, for [screenshots](../guide/themes.md#check-the-result-on-screen).

## Install

=== "Linux / WSL / macOS"

    ```bash
    git clone <repo-url> frontly-v1-mcp && cd frontly-v1-mcp
    uv venv --python 3.12 .venv
    uv pip install --python .venv/bin/python -e '.[dev,screenshot]'
    ```

=== "Windows (PowerShell)"

    ```powershell
    cd frontly-v1-mcp
    python -m venv .venv
    .\.venv\Scripts\Activate.ps1
    pip install -e '.[dev,screenshot]'
    ```

The `screenshot` extra installs Playwright. If Playwright's own browser is missing it falls back to the installed
Google Chrome.

## Get your Frontly token

The tool signs in as you, with the same token the editor uses.

1. Open <https://app.frontly.ai> and sign in.
2. Press **F12** → **Application** tab → **Cookies** → `https://app.frontly.ai`.
3. Copy the value of the cookie **`accessToken`**.

> [!IMPORTANT]
> The token gives full access to your Frontly account. Never paste it in a chat, a commit or a screenshot.
> If it leaks, sign out of Frontly to invalidate it.

## Store the token

Put it in a `.env` file at the repository root. The file is ignored by git and the tool loads it automatically
(variables already set in the environment win).

=== "zsh (Linux / WSL / macOS)"

    ```bash
    read -rs "T?Token: " && printf 'FRONTLY_TOKEN=%s\nFRONTLY_APP_ID=12345\n' "$T" > .env && unset T && chmod 600 .env
    ```

=== "bash"

    ```bash
    read -rsp "Token: " T && printf 'FRONTLY_TOKEN=%s\nFRONTLY_APP_ID=12345\n' "$T" > .env && unset T && chmod 600 .env
    ```

=== "PowerShell"

    ```powershell
    $env:FRONTLY_TOKEN = "paste-the-token-here"
    $env:FRONTLY_APP_ID = "12345"
    ```

Replace `12345` with the id of the app you want to work on by default (start with a test app). Add
`FRONTLY_ALLOWED_APPS=12345` to the same file so the tool refuses to change any other app.

| Variable | Meaning | Default |
|---|---|---|
| `FRONTLY_TOKEN` | your `accessToken` cookie | required |
| `FRONTLY_APP_ID` | default app for the CLI | none |
| `FRONTLY_ALLOWED_APPS` | apps that may be **changed**, e.g. `12345,67890` (reads are not limited); empty = all | none |
| `FRONTLY_READONLY` | `1` refuses every write | off |
| `FRONTLY_BACKUP_DIR` | where local backups go | `backups/` |
| `FRONTLY_CONFIG_TTL` | seconds the app config is cached between reads | `60` |
| `FRONTLY_TEST_USER_PASSWORD` | password given to test users created by `create_user`, so `check_page(as_user=...)` can sign in as them ([Users and access](../guide/users.md)) | none (random) |
| `FRONTLY_API_URL` | Frontly API base URL | the editor's API |

## Check it works

```bash
.venv/bin/frontly apps          # lists your apps: the token works
.venv/bin/frontly backup-all    # a JSON backup of every app in backups/
```

A `401` means the token was copied wrong or has expired: copy it again from the browser.
