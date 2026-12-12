# Action step `UPDATE_USER`

Update Active User — Update fields stored on the Active User's account

Fields common to every step: `id`, `type`, `parent` (id of the previous step or `null`), `conditions` (optional).

## Fields

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `values` | UserActionEditor |  |  |  |

## Real examples

```json
{
 "id": 1,
 "type": "UPDATE_USER",
 "parent": null,
 "values": [
  {
   "id": 1,
   "key": "first_name",
   "value": "Demo"
  }
 ]
}
```
