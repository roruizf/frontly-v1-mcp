# Block `InfoList`

`componentId: "InfoList"` — 8 properties in the editor panel.

## Properties

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `label` | DynamicString |  |  | needs data source · advanced · A visual label displayed at the top of most Blocks. Also used for your internal reference. |
| `labelColor` | ColorPicker |  |  | Label Color · advanced |
| `spreadsheet` | SpreadsheetSelect |  |  | Select the spreadsheet used to populate this Block with data |
| `rowId` | DynamicString |  |  | Row ID · needs data source · The frontly_id of the row you're displaying. Most of the time this is a dynamic variable. |
| `rowIdColumn` | SpreadsheetColumnSelect | `"frontly_id"` |  | Row Column · needs data source · The column to use in the row finding condition. Defaults to frontly_id. |
| `fieldData` | StaticFields |  |  | Fields · needs data source |
| `gridLayout` | Switch | `false` |  | Grid Layout · Display the form fields in a responsive grid instead of vertically stacking |
| `fetchIfHidden` | Switch | `false` |  | Fetch Data If Hidden · needs data source · advanced · Force this block to fetch it's data from the Google Sheet even if it's hidden. This is useful if you want to use the data in other blocks or if you want to make sure the data is loaded in advance in case you plan to reveal the block conditionally. |

## Real examples

```json
{
 "id": 7,
 "label": "InfoList (project 2)",
 "rowId": "2",
 "rowSpan": 1,
 "fieldData": {
  "order": [
   "Code",
   "Project",
   "Client",
   "Status",
   "Budget"
  ],
  "config": {
   "Due": {
    "active": false
   },
   "Code": {
    "active": true
   },
   "Start": {
    "active": false
   },
   "Budget": {
    "active": true
   },
   "Client": {
    "active": true
   },
   "Status": {
    "active": true
   },
   "Project": {
    "active": true
   },
   "Progress": {
    "active": false
   }
  }
 },
 "columnSpan": 1,
 "componentId": "InfoList",
 "spreadsheet": 114984,
 "layoutParent": 5,
 "fillRemainingSpace": true
}
```
