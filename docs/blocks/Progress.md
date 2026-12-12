# Block `Progress`

`componentId: "Progress"` — 3 properties in the editor panel.

## Properties

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `orientation` | Select | `"responsive"` | `horizontal`, `vertical`, `responsive` | Orientation |
| `hideTextHorizontal` | Switch | `false` |  | Hide Text When Horizontal |
| `steps` | MultiForm |  |  | Steps |

## Real examples

```json
{
 "id": 12,
 "label": "Progress",
 "steps": [
  {
   "id": 1,
   "label": "Brief",
   "description": "Scope agreed"
  },
  {
   "id": 2,
   "label": "Design",
   "description": "Mock-ups"
  },
  {
   "id": 3,
   "label": "Build",
   "description": "Development"
  },
  {
   "id": 4,
   "label": "Launch",
   "description": "Go live"
  }
 ],
 "rowSpan": 1,
 "columnSpan": 4,
 "componentId": "Progress",
 "orientation": "responsive",
 "layoutParent": null
}
```
