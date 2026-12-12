# Example: a public quote calculator

Northwind Studio (the [demo app](client-portal.md)) prices websites with a few formulas in a Google Sheet. The goal:
let a visitor get a price from their phone, and keep each quote as a lead. Live at
<https://frontly-mcp-demo.frontly.ai/quote>.

## The sheet is the engine

The `Quote` tab holds the inputs and the formulas; the `QuoteCalculator` block writes the inputs, the sheet
recalculates, and the block reads the results back. After importing the tab, Frontly inserted its `frontly_id`
column A, so the cells moved one column right (B → C): the page uses the new addresses.

| Cell | Content |
|---|---|
| C2 | number of pages (input) |
| C3 | online store, yes/no (input) |
| C4 | rush delivery, yes/no (input) |
| C7 | design = 400 + 150 × pages |
| C8 | development = 250 × pages, + 3000 with an online store |
| C9 | rush fee = 20 % of design + development, when chosen |
| C10 | total |

A switch arrives in the sheet as `TRUE`/`FALSE` or as the text `true`/`false`: the formulas accept both
(`OR(C3=TRUE, LOWER(C3&"")="true")`).

## How it was built

1. **Test the engine first** with `run_quote` (CLI `frontly quote`), before any page exists:
   8 pages with an online store → design 1600, development 5000, total 6600.
2. **Compose the page**: a title and the `QuoteCalculator` with two sections (*Your website*: pages, online store,
   rush delivery; *Your contact details*: name and e-mail, written to spare cells) and four results.
3. **Field rules**: pages must be a whole number above 0 (`isNumber`, `customRegex`, `customRegexError`), name 2–80
   characters, a valid e-mail. See [field rules](../guide/fields.md).
4. **Save the lead**: `onSubmit` runs a `GOOGLE` step that creates a `Quotes` row with `{{ inputs.C2 }}`,
   `{{ results.C10 }}`, `{{ time.now }}` and status `New`, then shows a thank-you notification. The `Quotes`
   columns have types (date, whole numbers, yes/no, status options).
5. **Test as a visitor** with `check_page` on a phone and a desktop, signed out: fill, submit, expect the total, check
   the `Quotes` row, delete the test rows.

## What we learned

- Values starting with `+` (phone numbers) become formula errors in Google Sheets: prefix them with `'` in the
  `GOOGLE` step (`create_row` does it for you).
- The calculator's empty-state message ("Complete the form in the Inputs section…") is fixed English text in
  Frontly.
- On a phone, results appear below the form: keep the form short or tell visitors to scroll.
- A quote calculator writes into the sheet on every calculation, so two visitors calculating at the same moment may
  read each other's numbers (not tested). Fine for a light public page; think twice for heavy traffic.
