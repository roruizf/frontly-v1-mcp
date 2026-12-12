# Block `Form`

`componentId: "Form"` — 16 properties in the editor panel.

## Properties

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `label` | DynamicString |  |  | needs data source · advanced · A visual label displayed at the top of most Blocks. Also used for your internal reference. |
| `labelColor` | ColorPicker |  |  | Label Color · advanced |
| `hideHeader` | Switch |  |  | needs data source · advanced · Hide the block header entirely so it doesn't take up any space |
| `spreadsheet` | SpreadsheetSelect |  |  | Select the spreadsheet used to populate this Block with data |
| `useDefaultsInEditMode` | Switch | `false` |  | Use Default Values In Edit Mode · advanced · shown if `Ufn(t)&&"edit"===t.mode` · Apply the default values to the form in edit mode. By default, default values will only be applied in create mode. |
| `gridLayout` | Switch | `false` |  | shown if `Ufn(t)` · Display the form fields in a responsive grid instead of vertically stacking |
| `fieldData` | StaticFields |  |  | Fields · needs data source · shown if `Ufn(t)` |
| `mode` | Select |  | `edit`, `create` | needs data source · Whether to Create new Google Sheet rows or Edit existing rows. |
| `rowId` | DynamicString |  |  | Row ID · needs data source · shown if `"edit"===t.mode` · The frontly_id of the row you're editing. Most of the time this is a dynamic variable. |
| `rowIdColumn` | SpreadsheetColumnSelect | `"frontly_id"` |  | Row Column · needs data source · shown if `"edit"===t.mode` · The column to use in the row finding condition. Defaults to frontly_id. |
| `submitText` | Input |  |  | Submit Button Text · needs data source · advanced · shown if `Ufn(t)` |
| `submitAction` | Action |  |  | Submit Action · needs data source · advanced · shown if `Ufn(t)` · This action runs in addition to the default create or update action |
| `disableDefaultAction` | Switch | `false` |  | Disable Default Submit Action · advanced · shown if `Ufn(t)` · By default, the Form automatically edits or creates a new record in the connected sheet. Disable this if you want to handle the action yourself with custom actions. |
| `hideSubmitButton` | Switch | `false` |  | Hide Submit Button · advanced · Hide the submit button and use custom actions to submit the form, triggered from somewhere outside the form |
| `clearOnSubmit` | Switch | `false` |  | Clear Form Values On Submit · advanced · shown if `"create"===t.mode` |
| `fetchIfHidden` | Switch | `false` |  | Fetch Data If Hidden · needs data source · advanced · Force this block to fetch it's data from the Google Sheet even if it's hidden. This is useful if you want to use the data in other blocks or if you want to make sure the data is loaded in advance in case you plan to reveal the block conditionally. |

## Real examples

```json
{
 "id": 2,
 "mode": "create",
 "label": "Project request",
 "rowSpan": 1,
 "customCss": {
  "blockLabel": "font-size: 13px; font-weight: 600; text-transform: uppercase; letter-spacing: .06em; color: #6b7280;",
  "blockContainer": "border-radius: 14px; border: 1px solid #e5e7eb; background: #ffffff; box-shadow: 0 1px 2px rgba(16,24,40,.04), 0 4px 16px rgba(16,24,40,.06); transition: box-shadow .2s ease, transform .2s ease; &:hover { box-shadow: 0 2px 4px rgba(16,24,40…"
 },
 "fieldData": {
  "order": [
   "Name",
   "Company",
   "Email",
   "Service",
   "Budget",
   "Message"
  ],
  "config": {
   "Date": {
    "active": false
   },
   "Name": {
    "label": "Your name",
    "active": true,
    "required": true,
    "maxOffset": "80",
    "minOffset": "2"
   },
   "Email": {
    "label": "E-mail",
    "active": true,
    "isEmail": true,
    "required": true
   },
   "Budget": {
    "label": "Budget (USD, optional)",
    "active": true,
    "required": false,
    "customRegex": "^$|^[1-9][0-9]*$",
    "customRegexError": "Enter a whole amount, e.g. 5000."
   },
   "Company": {
    "label": "Company (optional)",
    "active": true,
    "required": false,
    "maxOffset": "100"
   },
   "Message": {
    "label": "Message",
    "active": true,
    "required": false,
    "maxOffset": "1000",
    "componentId": "TextArea"
   },
   "Service": {
    "label": "Service",
    "active": true,
    "options": [
     {
      "label": "Website",
      "value": "Website"
     },
     {
      "label": "Online store",
      "value": "Online store"
     },
     {
      "label": "Mobile app",
      "value": "Mobile app"
     },
     {
      "label": "Branding",
      "value": "Branding"
     },
     {
      "label": "Other",
      "value": "Other"
     }
    ],
    "required": true,
    "componentId": "Select"
   }
  }
 },
 "columnSpan": 4,
 "gridLayout": true,
 "submitText": "Send request",
 "componentId": "Form",
 "spreadsheet": 114986,
 "layoutParent": null,
 "clearOnSubmit": true
}
```
