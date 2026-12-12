# Testing pages like a visitor

A screenshot shows the design; a visitor test shows whether the page **works**. `check_page` opens the live page
the way a person would, on a desktop and a phone screen.

```text
check_page(page_id, fill={"Number of pages": "8", "Online store": True, "Your name": "TEST (delete)",
                          "E-mail": "test@example.com"},
           submit="Calculate my quote", expect=["Total"])
```

| Option | Meaning |
|---|---|
| `signed_in` | `False` (default): a public visitor with no session. `True`: as you, through the editor's live-page link |
| `as_user` | a test user's id or e-mail: signed in as that end user (see [Users and access](users.md#test-as-a-user)) |
| `viewports` | `["desktop", "phone"]` (1440 px and 390 px wide) |
| `fill` | `{"Field label": value}`: fields are found by their visible label; `True` turns a switch on; select options are clicked by their text |
| `submit` | text of the button to press |
| `expect` | texts that must be visible at the end: a result label, or an error message in a negative test |
| `absent` | texts that must **not** be visible: another user's rows, a page a group must not see |

The report lists, per screen size: fields it could not fill, JavaScript errors, failed requests, how many
"required" messages are visible, expected texts that are missing, the page text and a screenshot. `ok` is true when
nothing is wrong.

From the command line:

```bash
frontly check-page 100868 --fill @good-values.json --submit "Calculate my quote" --expect "Total"
```

## Good habits

- Test **signed out** for public pages: that is what your visitors get.
- Run three passes on forms: empty, wrong values, good values (see [field rules](fields.md#test-the-rules)).
- A real submission **writes data**. Use an obvious name such as `TEST (delete)` and remove the rows with
  `delete_row` afterwards.
- The tool types at a human pace on purpose: Frontly forms keep values in browser state, and changes fired faster
  than a person types overwrite each other. A person never sees this; a fast script does.
- A `404` for `client_branding/<subdomain>.json` is Frontly looking for custom branding; it is harmless.
