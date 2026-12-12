# Action step `REFRESH_BLOCKS`

Refresh Blocks — Refresh the data in specific blocks on the page

Fields common to every step: `id`, `type`, `parent` (id of the previous step or `null`), `conditions` (optional).

## Fields

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `blocks` | MultiSelect |  |  | Blocks |

## Real examples

```json
{
 "id": 1,
 "type": "REFRESH_BLOCKS",
 "blocks": [
  900
 ],
 "parent": null
}
```
