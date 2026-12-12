# Action step `GOOGLE`



Fields common to every step: `id`, `type`, `parent` (id of the previous step or `null`), `conditions` (optional).

## Fields

_Could not be extracted from the bundle; use the real examples._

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
