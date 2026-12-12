# Block `QuoteCalculator`

`componentId: "QuoteCalculator"` — 10 properties in the editor panel.

## Properties

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `label` | DynamicString |  |  | needs data source · advanced · A visual label displayed at the top of most Blocks. Also used for your internal reference. |
| `labelColor` | ColorPicker |  |  | Label Color · advanced |
| `hideHeader` | Switch |  |  | needs data source · advanced · Hide the block header entirely so it doesn't take up any space |
| `spreadsheet` | SpreadsheetSelect |  |  | Select the spreadsheet used to populate this Block with data |
| `inputs` | GoogleSheetCellPicker |  |  |  |
| `results` | GoogleSheetCellPicker |  |  |  |
| `inputsLabel` | DynamicString |  |  | Inputs Label |
| `resultsLabel` | DynamicString |  |  | Results Label |
| `buttonLabel` | DynamicString |  |  | Button Label |
| `submitAction` | Action |  |  | Submit Action · needs data source · advanced · This action runs in addition to the default create or update action |

## Real examples

```json
{
 "id": 2,
 "label": "Website quote",
 "inputs": [
  {
   "cell": "C2",
   "label": "Number of pages",
   "section": "Your website",
   "isNumber": true,
   "required": true,
   "maxOffset": "100",
   "componentId": "Input",
   "customRegex": "^[1-9][0-9]*$",
   "defaultValue": "5",
   "customRegexError": "Enter a whole number above 0."
  },
  {
   "cell": "C3",
   "label": "Online store",
   "section": "Your website",
   "required": false,
   "componentId": "Switch",
   "defaultValue": false
  },
  {
   "cell": "C4",
   "label": "Rush delivery (+20 %)",
   "section": "Your website",
   "required": false,
   "componentId": "Switch",
   "defaultValue": false
  },
  {
   "cell": "E2",
   "label": "Your name",
   "section": "Your contact details",
   "required": true,
   "maxOffset": "80",
   "minOffset": "2",
   "componentId": "Input"
  },
  {
   "cell": "E3",
   "label": "E-mail",
   "isEmail": true,
   "section": "Your contact details",
   "required": true,
   "componentId": "Input"
  }
 ],
 "results": [
  {
   "cell": "C7",
   "label": "Design"
  },
  {
   "cell": "C8",
   "label": "Development"
  },
  {
   "cell": "C9",
   "label": "Rush fee"
  },
  {
   "cell": "C10",
   "label": "Total"
  }
 ],
 "rowSpan": 1,
 "customCss": {
  "blockLabel": "font-size: 13px; font-weight: 600; text-transform: uppercase; letter-spacing: .06em; color: #6b7280;",
  "blockContainer": "border-radius: 14px; border: 1px solid #e5e7eb; background: #ffffff; box-shadow: 0 1px 2px rgba(16,24,40,.04), 0 4px 16px rgba(16,24,40,.06); transition: box-shadow .2s ease, transform .2s ease; &:hover { box-shadow: 0 2px 4px rgba(16,24,40…"
 },
 "columnSpan": 4,
 "hideHeader": true,
 "buttonLabel": "Calculate my quote",
 "componentId": "QuoteCalculator",
 "inputsLabel": "Your website",
 "spreadsheet": 114987,
 "layoutParent": null,
 "resultsLabel": "Your quote (USD)",
 "submitAction": 1
}
```
