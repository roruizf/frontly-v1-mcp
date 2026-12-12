# Connect to Claude

The MCP server is `python -m frontly.server`. It reads the token from `.env`, so you do not pass it on the
command line.

## Claude Code

=== "Linux / WSL / macOS"

    ```bash
    cd frontly-v1-mcp
    claude mcp add frontly-v1 -- "$PWD/.venv/bin/python" -m frontly.server
    ```

=== "Windows"

    ```powershell
    cd frontly-v1-mcp
    claude mcp add frontly-v1 -- "$PWD\.venv\Scripts\python.exe" -m frontly.server
    ```

Check it with `/mcp` inside Claude Code: `frontly-v1` should list 43 tools.

## Claude Desktop

Edit `claude_desktop_config.json` (Settings → Developer → Edit config):

```json
{
  "mcpServers": {
    "frontly-v1": {
      "command": "/path/to/frontly-v1-mcp/.venv/bin/python",
      "args": ["-m", "frontly.server"],
      "cwd": "/path/to/frontly-v1-mcp"
    }
  }
}
```

On Windows use `C:\\path\\to\\frontly-v1-mcp\\.venv\\Scripts\\python.exe`. Restart Claude Desktop afterwards.

## First message

Start every session by giving Claude the context:

> Use the frontly-v1 tools. Work on app 12345 only. Read the app first, never edit an existing page (create or
> duplicate one), and always do a dry run before saving.

The [example prompts](../guide/prompts.md) go further.
