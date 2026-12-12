# Action step `OPEN_AI`

AI Request — Trigger a request to an AI service like OpenAI or Claude

Fields common to every step: `id`, `type`, `parent` (id of the previous step or `null`), `conditions` (optional).

## Fields

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `prompt` | TextArea |  |  | Prompt |
| `model` | OpenAiModelSelect |  |  | Model |
| `responseType` | Select | `"text"` | `text`, `object` | Response Type · Choose the type of response formatting to expect from the AI. |
| `objectSchema` | KeyValuePairs |  |  | Response Object Fields · shown if `"object"===(0,ru.get)(t,"responseType","text")` · Define custom fields for the AI to respond with, which can be used in the next steps |
| `examples` | MultiForm |  |  | Training Examples |

## Real examples

```json
{
 "id": 1,
 "type": "OPEN_AI",
 "parent": null,
 "prompt": "Write a one-line tagline for a web studio.",
 "responseType": "text"
}
```
