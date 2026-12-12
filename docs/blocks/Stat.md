# Block `Stat`

`componentId: "Stat"` — 18 properties in the editor panel.

Metrics (`metric`) and the extra fields each one needs:

```json
{"Count": [], "Average": ["field"], "Sum": ["field"], "Maximum": ["field"], "Minimum": ["field"], "Median": ["field"], "Mode": ["field"], "Unique Count": ["field"], "Boolean Count": ["field"], "Field Count": ["field", "operator", "value"], "Percentage": ["field", "operator", "value"], "Ratio": ["field", "value"]}
```

## Properties

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `hideHeader` | Switch |  |  | needs data source · advanced · Hide the block header entirely so it doesn't take up any space |
| `valueType` | Select | `"calculated"` | `calculated`, `manual` | Value Type · **required** · advanced · Whether the value is calculated from spreadsheet rows or a manual value |
| `label` | DynamicString |  |  | needs data source · advanced · A visual label displayed at the top of most Blocks. Also used for your internal reference. |
| `labelColor` | ColorPicker |  |  | Label Color · advanced |
| `spreadsheet` | SpreadsheetSelect |  |  | Select the spreadsheet used to populate this Block with data |
| `metric` | MetricBrowser | `"Count"` |  | Metric · **required** · needs data source · shown if `"calculated"===t.valueType` |
| `fontColor` | ColorPicker |  |  | Font Color |
| `manualValue` | DynamicString | `""` |  | Manual Value · **required** · shown if `"manual"===t.valueType` · Enter a value to display in the stat |
| `size` | Select | `"medium"` | `extraSmall`, `small`, `medium`, `large` | Size · **required** · needs data source |
| `field` | SpreadsheetColumnSelect |  |  | Metric Field · needs data source · shown if `metrics[t.metric].includes("field")` · The spreadsheet column to use in the metric calculation |
| `operator` | OperatorSelect | `"equals"` |  | Operator · **required** · needs data source · shown if `metrics[t.metric].includes("operator")` · The operator to use in in the metric calculation, comparing the field and value |
| `visibleFilters` | VisibleFiltersConfig |  |  | needs data source · Allow users to filter the visible data with Input fields and Select dropdowns |
| `hiddenFilters` | HiddenFiltersConfig |  |  | needs data source · Filter the initial data that users can access |
| `statPrefix` | DynamicString | `""` |  | Stat Prefix · **required** · advanced · Text to display before the metric value |
| `statSuffix` | DynamicString | `""` |  | Stat Suffix · **required** · advanced · Text to display after the metric value |
| `decimalPlaces` | Input | `0` |  | Decimal Places · advanced · The number of decimal places to display |
| `value` | DynamicString | `""` |  | Metric Value · **required** · needs data source · shown if `metrics[t.metric].includes("value")` · The value to use in the metric calculation |
| `clickAction` | Action |  |  | Click Action · needs data source · advanced · This action runs when you click |

## Real examples

```json
{
 "id": 6,
 "size": "extraSmall",
 "field": "Budget",
 "label": "Budget in progress (USD)",
 "metric": "Sum",
 "rowSpan": 1,
 "customCss": {
  "blockLabel": "font-size: 12px; font-weight: 600; text-transform: uppercase; letter-spacing: .08em; color: #4f46e5;",
  "blockContainer": "border-radius: 14px; border: 1px solid #e0e7ff; background: linear-gradient(135deg, #eef2ff 0%, #ffffff 70%); box-shadow: 0 4px 16px rgba(79,70,229,.10);"
 },
 "valueType": "calculated",
 "columnSpan": 1,
 "componentId": "Stat",
 "spreadsheet": 114984,
 "layoutParent": 2,
 "decimalPlaces": 0,
 "hiddenFilters": [
  {
   "id": 1,
   "key": "Status",
   "label": "Status",
   "value": "In progress"
  }
 ],
 "fillRemainingSpace": true
}
```

```json
{
 "id": 3,
 "size": "extraSmall",
 "label": "Active projects",
 "metric": "Count",
 "rowSpan": 1,
 "customCss": {
  "blockLabel": "font-size: 12px; font-weight: 600; text-transform: uppercase; letter-spacing: .08em; color: #4f46e5;",
  "blockContainer": "border-radius: 14px; border: 1px solid #e0e7ff; background: linear-gradient(135deg, #eef2ff 0%, #ffffff 70%); box-shadow: 0 4px 16px rgba(79,70,229,.10);"
 },
 "valueType": "calculated",
 "columnSpan": 1,
 "componentId": "Stat",
 "spreadsheet": 114984,
 "layoutParent": 2,
 "decimalPlaces": 0,
 "hiddenFilters": [
  {
   "id": 1,
   "key": "Status",
   "label": "Status",
   "value": "In progress"
  }
 ],
 "fillRemainingSpace": true
}
```
