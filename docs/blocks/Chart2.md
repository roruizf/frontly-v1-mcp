# Block `Chart2`

`componentId: "Chart2"` — 26 properties in the editor panel.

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
| `chartType` | Select | `"bar"` | `bar`, `pie`, `line`, `area` | Chart Style · needs data source |
| `valueField` | SpreadsheetColumnSelect |  |  | Value Field · needs data source · Select the spreadsheet column that contains the numeric value to use in your chart segments |
| `labelField` | SpreadsheetColumnSelect |  |  | Label Field · needs data source · The spreadsheet field to use for the chart segment label |
| `groupByField` | SpreadsheetColumnSelect |  |  | Group By Field · needs data source · shown if `"pie"!==t.chartType` · Optional - Group results by one of your record fields |
| `groupByMetric` | Select | `"count"` | `sum`, `average`, `count`, `percent` | Grouping Metric · needs data source · shown if `t.groupByField` · The metric to display for your grouped results. |
| `dateGroupingInterval` | Select |  | `None`, `day`, `month`, `year` | Date Grouping Interval · needs data source · shown if `t.groupByField` |
| `colorTheme` | Select | `"default"` | `default`, `contrast`, `blues`, `greens`, `flower` | Color Theme · **required** · needs data source · shown if `0===(0,ru.get)(t,"customColorScheme",[]).length` |
| `customColorScheme` | ColorThemeEditor |  |  | Custom Color Theme · **required** · needs data source |
| `showValues` | Switch | `true` |  | Show Values · needs data source · shown if `"PieChart"!==t.chartType` |
| `showLegend` | Switch | `true` |  | Show Legend · needs data source · shown if `"PieChart"===t.chartType` |
| `showLabels` | Switch | `true` |  | Show Labels · needs data source · shown if `["BarChart"].includes(t.chartType)` |
| `decimalPlaces` | Input | `0` |  | Decimal Places · advanced · The number of decimal places to display in chart values |
| `sorting` | Select |  | `None`, `asc`, `desc` | Sorting · needs data source · advanced · Sort the results in the chart |
| `sortBy` | Select | `"value"` | `value`, `key` | Sort By · needs data source · advanced · shown if `t.groupByField` |
| `fetchIfHidden` | Switch | `false` |  | Fetch Data If Hidden · needs data source · advanced · Force this block to fetch it's data from the Google Sheet even if it's hidden. This is useful if you want to use the data in other blocks or if you want to make sure the data is loaded in advance in case you plan to reveal the block conditionally. |

## Real examples

```json
{
 "id": 9,
 "label": "Chart2 (budget by status)",
 "rowSpan": 1,
 "chartType": "bar",
 "columnSpan": 1,
 "labelField": "Status",
 "valueField": "Budget",
 "componentId": "Chart2",
 "spreadsheet": 114984,
 "groupByField": "Status",
 "layoutParent": 8,
 "groupByMetric": "sum",
 "recordClickAction": "none",
 "fillRemainingSpace": true
}
```
