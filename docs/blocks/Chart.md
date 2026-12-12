# Block `Chart`

`componentId: "Chart"` — 41 properties in the editor panel.

## Properties

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `label` | DynamicString |  |  | needs data source · advanced · A visual label displayed at the top of most Blocks. Also used for your internal reference. |
| `labelColor` | ColorPicker |  |  | Label Color · advanced |
| `spreadsheet` | SpreadsheetSelect |  |  | Select the spreadsheet used to populate this Block with data |
| `visibleFilters` | VisibleFiltersConfig |  |  | needs data source · Allow users to filter the visible data with Input fields and Select dropdowns |
| `visibleFiltersTheme` | Select | `"white"` | `white`, `grey` | Color Theme · needs data source |
| `hiddenFilters` | HiddenFiltersConfig |  |  | needs data source · Filter the initial data that users can access |
| `showSearch` | Switch | `true` |  | needs data source · Display a search bar allowing users to easily filter results |
| `hideHeader` | Switch |  |  | needs data source · advanced · Hide the block header entirely so it doesn't take up any space |
| `recordClickAction` | Select | `"default"` | `default`, `custom`, `action`, `none` | Record Click Action · needs data source · Determine what to do when a user clicks on a record in a list of data |
| `customRecordClickAction` | Action |  |  | Custom Click Action · shown if `"action"===t.recordClickAction` |
| `detailViewSettings` | DetailViewConfig |  |  | Edit Detail View · needs data source · shown if `["custom","default"].includes(t.recordClickAction)` · Edit the default view displayed when a record is clicked |
| `chartType` | Select | `"BarChart"` | `BarChart`, `PieChart`, `Line` | Chart Style · needs data source |
| `variant` | Select |  | `Horizontal`, `Vertical` | Variant · needs data source · shown if `"BarChart"===t.chartType` |
| `variant` | Select |  | `Filled`, `Doughnut` | Variant · needs data source · shown if `"PieChart"===t.chartType` |
| `labelKey` | SpreadsheetColumnSelect |  |  | Label Field · needs data source · The spreadsheet field to use for the chart segment label |
| `valuePrefix` | DynamicString | `""` |  | Value Prefix · **required** · advanced · Text to display before the value |
| `valueSuffix` | DynamicString | `""` |  | Value Suffix · **required** · advanced · Text to display before the value |
| `valueKey` | SpreadsheetColumnSelect |  |  | Value Field · needs data source · Select the spreadsheet column that contains the numeric value to use in your chart segments |
| `colorScheme` | Select | `5` | `5`, `1`, `2`, `3`, `4`, `6` | Color Theme · **required** · needs data source · shown if `0===(0,ru.get)(t,"customColorScheme",[]).length` |
| `customColorScheme` | ColorThemeEditor |  |  | Custom Color Theme · **required** · needs data source · shown if `"Line"!==t.chartType&&6===t.colorScheme` |
| `fillColor` | ColorPicker | `""` |  | Custom Color · shown if `"Line"===t.chartType&&6===t.colorScheme` |
| `enableFill` | Switch | `true` |  | Enable Fill · needs data source · shown if `"Line"===t.chartType` · Create a shaded region between the line and the x-axis |
| `barGap` | Input | `15` |  | Bar Gap · needs data source · shown if `"BarChart"===t.chartType` |
| `barBorderRadius` | Input | `12` |  | Bar Border Radius · needs data source · shown if `"BarChart"===t.chartType` |
| `flexContainerWidth` | Switch | `true` |  | Flex Container Width · needs data source · shown if `"BarChart"===t.chartType&&"Vertical"===(0,ru.get)(t,"variant","Horizontal")` |
| `flexBarThickness` | Switch | `true` |  | Flex Bar Width · needs data source · shown if `"BarChart"===t.chartType&&"Vertical"===(0,ru.get)(t,"variant","Horizontal")` |
| `barThickness` | Input | `10` |  | Bar Thickness · needs data source · shown if `"BarChart"===t.chartType` |
| `showLegend` | Switch | `true` |  | Show Legend · needs data source · shown if `"PieChart"===t.chartType` |
| `showLabels` | Switch | `true` |  | Show Labels · needs data source · shown if `["BarChart"].includes(t.chartType)` |
| `groupByColumn` | SpreadsheetColumnSelect |  |  | Group By · needs data source · Optional - Group results by one of your spreadsheet fields |
| `position` | Select | `"left"` | `above`, `below`, `right`, `left` | Position · shown if `"PieChart"===t.chartType&&"horizontal"===(0,ru.get)(t,"orientation","horizontal")&&t.showLegend` · The position of the legend relative to the chart |
| `characterLimit` | Input | `""` |  | Label Character Limit · shown if `"Line"!==t.chartType&&t.showLegend` · Specify the maximum number of characters or digits to display. Leave blank to show the full value. |
| `legendWidth` | Input | `""` |  | Label Container Width · shown if `"Line"!==t.chartType&&["right","left"].includes(t.position)&&t.showLegend` · Define the width of the labels for this block |
| `groupByMetric` | Select | `"count"` | `sum`, `average`, `count`, `percent` | Grouping Metric · needs data source · shown if `t.groupByColumn` · The metric to display for your grouped results. |
| `decimalPlaces` | Input | `0` |  | Decimal Places · advanced · The number of decimal places to display in chart values |
| `scaling` | Select | `"dynamic"` | `dynamic`, `static` | Scaling Type · needs data source · advanced |
| `yMin` | Input | `""` |  | Minimum Value · advanced · shown if `"static"===t.scaling&&"Line"===t.chartType` |
| `yMax` | Input | `""` |  | Maximum Value · advanced · shown if `"static"===t.scaling&&"Line"===t.chartType` |
| `sorting` | Select |  | `None`, `asc`, `desc` | Sorting · needs data source · advanced · Sort the results in the chart |
| `sortBy` | Select | `"value"` | `value`, `key` | Sort By · needs data source · advanced · shown if `t.groupByColumn` |
| `fetchIfHidden` | Switch | `false` |  | Fetch Data If Hidden · needs data source · advanced · Force this block to fetch it's data from the Google Sheet even if it's hidden. This is useful if you want to use the data in other blocks or if you want to make sure the data is loaded in advance in case you plan to reveal the block conditionally. |

## Real examples

```json
{
 "id": 9,
 "label": "Budget by client",
 "rowSpan": 1,
 "variant": "Doughnut",
 "labelKey": "Client",
 "position": "below",
 "valueKey": "Budget",
 "chartType": "PieChart",
 "customCss": {
  "blockLabel": "font-size: 13px; font-weight: 600; text-transform: uppercase; letter-spacing: .06em; color: #6b7280;",
  "blockContainer": "border-radius: 14px; border: 1px solid #e5e7eb; background: #ffffff; box-shadow: 0 1px 2px rgba(16,24,40,.04), 0 4px 16px rgba(16,24,40,.06); transition: box-shadow .2s ease, transform .2s ease; &:hover { box-shadow: 0 2px 4px rgba(16,24,40…"
 },
 "columnSpan": 1,
 "showLegend": true,
 "colorScheme": 5,
 "componentId": "Chart",
 "spreadsheet": 114984,
 "layoutParent": 7,
 "decimalPlaces": 0,
 "recordClickAction": "none",
 "fillRemainingSpace": true
}
```
