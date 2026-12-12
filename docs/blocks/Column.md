# Block `Column`

`componentId: "Column"` — 12 properties in the editor panel.

## Properties

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `label` | Input |  |  | Reference Label · An internal label for your own reference only. |
| `gap` | Input | `20` |  | Item Spacing · The space between the items in the row |
| `backgroundImage` | DynamicString |  |  | Background Image |
| `backgroundSize` | Select | `"cover"` | `cover`, `contain` | Background Size · shown if `t.showBackground` |
| `backgroundPosition` | Select | `"center"` | `center`, `top`, `bottom`, `left`, `right` | Background Position · shown if `t.showBackground` |
| `showOverlay` | Switch | `false` |  | Show Overlay · needs data source · advanced · shown if `t.showBackground` |
| `overlayColor` | ColorPicker |  |  | Overlay Color · advanced · shown if `t.showBackground&&t.showOverlay` |
| `blockHierarchy` | BlockHierarchy |  |  | Configure the blocks inside this Row |
| `verticalAlignment` | SelectToggle | `"flex-start"` |  | Horizontal Alignment · Define how the items align horizontally |
| `horizontalAlignment` | SelectToggle | `"flex-start"` |  | Vertical Alignment · Define how the items align vertically within a column with a specified height. |
| `clickAction` | Action |  |  | Click Action |
| `switchToRow` | SwitchComponent |  |  |  |

## Real examples

_No example in the demo app yet. Create one in the editor once and read it with `get_page`._
