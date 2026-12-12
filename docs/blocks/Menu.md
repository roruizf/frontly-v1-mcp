# Block `Menu`

`componentId: "Menu"` — 4 properties in the editor panel.

## Properties

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `items` | MultiForm |  |  | Menu Item |
| `icon` | Select | `"FiMoreHorizontal"` | `FiMoreHorizontal`, `FiMoreVertical`, `FiMenu` | Icon |
| `color` | ColorPicker |  |  | Color |
| `height` | Input | `25` |  | Height · The height of the icon in pixels |

## Real examples

```json
{
 "id": 6,
 "icon": "FiMoreHorizontal",
 "items": [
  {
   "id": 1,
   "icon": "FiSmile",
   "label": "Say hello",
   "clickAction": 3
  },
  {
   "id": 2,
   "icon": "FiFolder",
   "label": "Go to projects",
   "clickAction": 4
  }
 ],
 "label": "Menu",
 "rowSpan": 1,
 "columnSpan": 1,
 "componentId": "Menu",
 "layoutParent": 2,
 "fillRemainingSpace": true
}
```
