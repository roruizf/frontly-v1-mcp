# Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `401` on any command | token wrong or expired | copy the `accessToken` cookie again ([Installation](../getting-started/installation.md#get-your-frontly-token)) |
| `Missing token` | no `FRONTLY_TOKEN` in the environment or `.env` | create `.env` at the repository root |
| `Pass --app or set FRONTLY_APP_ID` | CLI without a default app | add `--app <id>` or set `FRONTLY_APP_ID` |
| save refused: `spreadsheet=… is not a data source of the app` | wrong data source id | read ids with `get_app` / `frontly sources` |
| save refused: unknown `componentId` | typo or a block from another product | see the [block catalog](../blocks/README.md) |
| warning: field not in headers | column key misspelled, or a sheet title used instead of the key | use the keys from `list_data_sources` |
| `No valid Google Sheets credentials` | the app has no Google connection | see [Data and Google Sheets](../guide/data.md#connect-a-google-sheet) |
| cell addresses off by one after import | Frontly added `frontly_id` at column A | re-read the sheet; everything moved one column right |
| a change you made in the editor is not seen | config cache (60 s) | wait a minute, or `FRONTLY_CONFIG_TTL=0` |
| screenshot shows empty blocks | sheet data still loading | raise `--wait` to 30 |
| screenshot fails to launch a browser | Playwright browser missing | `playwright install chromium`, or install Google Chrome |
| a restored version appears as a new page | that is how Frontly restores history | rename or delete the extra page |
| something that used to work fails | Frontly changed its API or editor | open the editor with DevTools, repeat the action, *Copy as cURL* and compare with `docs/API.md` |
