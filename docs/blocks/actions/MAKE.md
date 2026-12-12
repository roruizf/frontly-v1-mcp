# Action step `MAKE`

'Make' Scenario — Trigger a Scenario in the 'Make' automation platform

Fields common to every step: `id`, `type`, `parent` (id of the previous step or `null`), `conditions` (optional).

## Fields

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `scenario` | MakeScenarioSelect |  |  | Scenario |
| `values` | KeyValuePairs |  |  | Values |
| `waitForResponse` | Switch | `false` |  | Wait For Response · Wait for the webhook to return a response before continuing |

## Real examples

```json
{
 "id": 1,
 "type": "MAKE",
 "parent": null,
 "values": [
  {
   "id": 1,
   "key": "project",
   "value": "P-101"
  }
 ],
 "scenario": null
}
```
