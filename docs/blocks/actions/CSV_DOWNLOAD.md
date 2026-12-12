# Action step `CSV_DOWNLOAD`

CSV Download — Download the data from an active block as a CSV file

Fields common to every step: `id`, `type`, `parent` (id of the previous step or `null`), `conditions` (optional).

## Fields

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `block` | Select |  |  | Block · Select the block to download the data from |
| `fileName` | Input |  |  | File Name · The name of the file to download. Defaults to 'data'. Don't include the .csv extension in the filename. |
| `headers` | MultiSelect |  |  | Columns · The columns to include in the CSV download. Leave empty to include all columns. |

## Real examples

```json
{
 "id": 1,
 "type": "CSV_DOWNLOAD",
 "block": 900,
 "parent": null,
 "fileName": "clients"
}
```
