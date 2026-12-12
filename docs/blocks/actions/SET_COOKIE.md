# Action step `SET_COOKIE`

Set Browser Cookie — Set a browser cookie

Fields common to every step: `id`, `type`, `parent` (id of the previous step or `null`), `conditions` (optional).

## Fields

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `key` | DynamicString |  |  | Key |
| `value` | DynamicString |  |  | Value |
| `expiryTime` | Input |  |  | Expiry Time (hours) · Specify the expiry time in hours for the cookie |

## Real examples

```json
{
 "id": 1,
 "key": "gallery_demo",
 "type": "SET_COOKIE",
 "value": "set",
 "parent": null,
 "expiryTime": "1"
}
```
