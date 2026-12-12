# Action step `NOTIFICATION`

Notification — Trigger a popup notification

Fields common to every step: `id`, `type`, `parent` (id of the previous step or `null`), `conditions` (optional).

## Fields

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `text` | DynamicString |  |  | Notification Text |
| `notificationType` | Select | `"SUCCESS"` | `SUCCESS`, `ERROR` | Type |

## Real examples

```json
{
 "id": 1,
 "text": "{{ form.city }} / {{ form.service }} / {{ form.urgent }} / {{ form.notes }}",
 "type": "NOTIFICATION",
 "parent": null,
 "notificationType": "SUCCESS"
}
```

```json
{
 "id": 2,
 "text": "Thanks! We saved your quote and will be in touch.",
 "type": "NOTIFICATION",
 "parent": 1,
 "notificationType": "SUCCESS"
}
```
