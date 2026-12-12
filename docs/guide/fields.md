# Forms, field types and validation

Good forms decide three things for every field: **what type of value** it holds, **whether it is required**, and
**which values are valid**. Frontly checks these in the browser before anything is written, and the data source
has its own column types. Get both right.

## Column types (the data source)

Each column of a data source has settings (the editor's *Edit fields* panel). Set them with
`set_column_types` (CLI: `frontly column-types`):

| `type` | Use for | Stored as |
|---|---|---|
| `text` | names, e-mails, phone numbers, free text | as typed |
| `integer` | counts (pages, units, hours) | digits only, e.g. `12` |
| `float` | amounts, measures | dot for decimals, e.g. `3.5` |
| `date` | dates and timestamps | the app's date format (below) |
| `boolean` (with `componentId: "Switch"`) | yes/no | `TRUE` / `FALSE` |
| any type with `componentId: "Select"` and `options` | a fixed list (status, region) | one of the option values |

```text
set_column_types(114984, {"Due": {"type": "date", "componentId": "DateTimePicker"},
                          "Budget": {"type": "integer"},
                          "Status": {"componentId": "Select", "options": [{"label": "Planned", "value": "Planned"},
                                                                          {"label": "Done", "value": "Done"}]}})
```

`create_row` and `update_row` check values against these types **before writing**: unknown columns, `1.5` in a
whole-number column, `3,5` instead of `3.5`, an unknown option or a text that is not a date are refused. Dates are
rewritten in the app's format, yes/no values become `TRUE`/`FALSE`, and a value starting with `+` or `=` is stored
as text (otherwise Google Sheets turns `+56 9…` into a formula error).

## Date format

The app's date format (`date_format` in the app settings) decides how dates are written and shown, and what
`{{ time.now }}` produces:

```text
update_app_settings({"date_format": {"inputDate": "YYYY-MM-DD", "inputTime": "HH:mm"}})
```

Frontly's default is `YYYY/MM/DD` without time. Use the same format in the sheet's column format, so Google Sheets
treats the value as a real date (sortable, filterable).

## Field rules (forms and quote calculators)

Form fields and `QuoteCalculator` inputs accept these rules. They are checked in this order, exactly as Frontly's
validator does:

| Rule | Effect | Notes |
|---|---|---|
| `customRegex` + `customRegexError` | the value must match the pattern | **checked first, even when the field is empty and optional**: an optional field needs `^$\|…` |
| `isTrue` | a checkbox/switch must be on | `required` does not apply to switches |
| `required` | must not be empty | **on by default**: set `"required": false` for optional fields |
| `isNumber` | digits and one dot (`12`, `3.5`) | no minus sign, no comma |
| `isPrice` | a price such as `1,250.50` | |
| `minOffset` / `maxOffset` | numbers: minimum/maximum value; text: minimum/maximum length | whole numbers only |
| `isAlphabetical` | only `a-z`, `A-Z` and spaces | **rejects accents and ñ**: do not use it for names in Spanish |
| `isEmail` | `name@domain.tld` | |

Patterns that work well:

| Field | Rules |
|---|---|
| Whole number > 0 | `isNumber`, `customRegex: "^[1-9][0-9]*$"`, `customRegexError: "Enter a whole number above 0."`, `maxOffset` |
| Phone | `customRegex: "^\\+?[0-9 ()-]{8,20}$"` with an example in the error text |
| Name | `required`, `minOffset: "2"`, `maxOffset: "80"` (no `isAlphabetical`) |
| Optional company | `required: false`, `maxOffset: "100"` |
| E-mail | `required`, `isEmail` |
| Optional with a pattern | `required: false`, `customRegex: "^$\|^[0-9]{4}$"` |

`validate_page` and every dry run check these rules: impossible offsets, regexes that do not compile, optional
fields whose regex rejects empty, `isAlphabetical` on names, selects without options, wrong cell addresses.

## Messages in the visitor's language

Validation messages are app texts that can be translated (`translations` in the app settings):

```text
update_app_settings({"translations": {
  "validationRequired": "Este campo es obligatorio.",
  "validationInvalidEmail": "Ingresa un correo válido.",
  "validationInvalidNumber": "Ingresa solo números.",
  "valiationInvalidAlphabetical": "Solo se permiten letras y espacios.",
  "validationMinOffsetNumber": "El valor mínimo es", "validationMaxOffsetNumber": "El valor máximo es",
  "validationMinOffsetText": "Largo mínimo:", "validationMaxOffsetText": "Largo máximo:",
  "validationChecked": "Debes marcar esta opción."}})
```

(`valiationInvalidAlphabetical` is spelled that way in Frontly.) Custom regex errors use your own
`customRegexError` text.

## Test the rules

Use [check_page](testing.md) three times: submit the empty form (every required field must complain), submit wrong
values (each rule must show its message), and submit good values (the result appears and the row is stored with the
right types). Delete the test rows afterwards.
