# Action step `WEBHOOK`

Webhook — Send a POST request to an external server

Fields common to every step: `id`, `type`, `parent` (id of the previous step or `null`), `conditions` (optional).

## Fields

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `method` | Select | `"POST"` | `POST`, `GET`, `PUT` | Method |
| `runLocation` | Select | `"frontEnd"` | `frontEnd`, `backEnd` | Run Location |
| `url` | DynamicString |  |  | URL |
| `headers` | KeyValuePairs |  |  | Headers |
| `body` | KeyValuePairs |  |  | Body · shown if `["POST","PUT"].includes((0,ru.get)(t,"method","POST"))` |
| `customBody` | TextArea |  |  | Custom Body JSON (Advanced) · shown if `["POST","PUT"].includes((0,ru.get)(t,"method","POST"))` |
| `waitForResponse` | Switch | `false` |  | Wait For Response · Wait for the webhook to return a response before continuing |
| `waitForRealtimeWebhook` | Switch | `false` |  | Wait For Realtime Webhook · Wait for a response via the realtime webhook endpoint to return a response before continuing |

## Real examples

_No example in the demo app yet._
