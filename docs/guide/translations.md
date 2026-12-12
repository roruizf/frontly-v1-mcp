# Translations

Frontly draws some texts itself: the search box, filter labels, form validation messages, notifications, the
detail view's buttons, calendar day letters, the user menu, the profile page and filter operators. Settings ›
Translations replaces them, in another language or with other wording. Everything else (page titles, block labels,
button texts, the login header) you write in the pages and settings themselves, in any language.

```text
list_translations(category="Validation")      # key, English default, current translation
set_translations({"validationRequired": "Este campo es obligatorio.",
                  "searchText": "Buscar",
                  "noResultsMatch": "Ningún resultado coincide con la búsqueda"}, dry_run=False)
```

Verified on the demo app: the public *Request a project* form, sent empty, shows *Este campo es obligatorio.* under
each required field (desktop and phone); the *Tasks* table's search box shows *Buscar* and, with no match,
*Ningún resultado coincide con la búsqueda*.

- `set_translations` merges with the current translations; an empty text removes one (the English default comes
  back); `replace=True` makes the given set the whole list. Unknown keys are refused.
- The keys (112) come from the editor: `list_translations` shows them by category (Filters, Form, Validation,
  Detail view, Calendar, User profile, Password reset, Operators, Upload widget, Confirmation, Login and sign-up,
  Other).
- The editor lists the calendar month names, but this version of the live app does not read them.
- The texts of the login page are set with `set_signup_settings(authentication={...})`
  ([Users and access](users.md)).

Stored as `app.translations = {key: text}` and saved whole with `POST /app_settings/ {translations}`.
