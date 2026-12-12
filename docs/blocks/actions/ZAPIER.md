# Action step `ZAPIER`

Zapier Trigger — Trigger a Zap in 'Zapier' automation platform

Fields common to every step: `id`, `type`, `parent` (id of the previous step or `null`), `conditions` (optional).

## Fields

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `webhookUrl` | Input |  |  | Webhook URL |
| `values` | KeyValuePairs |  |  | Values |
| `waitForResponse` | Switch | `false` |  | Wait For Response · Wait for the webhook to return a response before continuing |

## Real examples

```json
{
 "id": 1,
 "type": "ZAPIER",
 "parent": null,
 "values": [
  {
   "id": 1,
   "key": "project",
   "value": "P-101"
  }
 ],
 "webhookUrl": "<hidden>"
}
```
