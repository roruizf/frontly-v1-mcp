# Action step `GOOGLE`

Data Source Request — Create, update or delete a Data Source row

Fields common to every step: `id`, `type`, `parent` (id of the previous step or `null`), `conditions` (optional).

## Fields

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `spreadsheet` | SpreadsheetSelect |  |  | Select the spreadsheet used to populate this Block with data |
| `actionType` | Select | `"create"` | `get`, `create`, `edit`, `delete` | Action Type · shown if `t.spreadsheet` |
| `rowId` | DynamicString |  |  | Row ID · shown if `["get","edit","delete"].includes((0,ru.get)(t,"actionType","create"))` · The frontly_id of the row to update |
| `rowIdColumn` | Select | `"frontly_id"` |  | Row Column · shown if `!s&&["get","edit","delete"].includes((0,ru.get)(t,"actionType","create"))` · The column to use in the row finding condition. Defaults to frontly_id. |
| `formData` | GoogleForm |  |  | shown if `t.spreadsheet&&["edit","create"].includes((0,ru.get)(t,"actionType","create"))` · Enter the values to submit to the Google Sheet row. Empty values will be omitted. |
| `disableSuccessNotification` | Switch |  |  | Disable Success Notification · shown if `!["get"].includes((0,ru.get)(t,"actionType","create"))` · Disable the success notification popup |
| `successNotificationText` | DynamicString |  |  | Success Notification Text · shown if `!t.disableSuccessNotification&&!["get"].includes((0,ru.get)(t,"actionType","create"))` · Disable the success notification popup |

## Real examples

```json
{
 "id": 1,
 "type": "GOOGLE",
 "parent": null,
 "formData": {
  "Date": "{{ time.now }}",
  "Name": "{{ inputs.E2 }}",
  "Email": "{{ inputs.E3 }}",
  "Pages": "{{ inputs.C2 }}",
  "Status": "New",
  "Total USD": "{{ results.C10 }}",
  "Online store": "{{ inputs.C3 }}",
  "Rush delivery": "{{ inputs.C4 }}"
 },
 "actionType": "create",
 "spreadsheet": 114988
}
```

```json
{
 "id": 1,
 "type": "GOOGLE",
 "parent": null,
 "formData": {
  "Task": "Gallery test task",
  "Status": "To do"
 },
 "actionType": "create",
 "spreadsheet": 114985
}
```
