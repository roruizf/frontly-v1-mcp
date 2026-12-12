# Action step `AI_GENERATE_RECORDS`

Generate Records (BETA) — Generate one or more records using AI

Fields common to every step: `id`, `type`, `parent` (id of the previous step or `null`), `conditions` (optional).

## Fields

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `prompt` | TextArea |  |  | Prompt |
| `model` | OpenAiModelSelect |  |  | Model |
| `dataSource` | SpreadsheetSelect |  |  | Data Source · Select the data source to generate records for |
| `aiResponseView` | Switch | `false` |  | Enable AI Response View · Show an auto-generated modal with the AI's response |
| `fieldData` | GenerateRecordsFieldEditor |  |  | Fields · shown if `t.dataSource` |

## Real examples

```json
{
 "id": 1,
 "type": "AI_GENERATE_RECORDS",
 "parent": null,
 "prompt": "Three tasks for a website launch",
 "dataSource": 114985,
 "aiResponseView": true
}
```
