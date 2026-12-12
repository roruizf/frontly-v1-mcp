# Action step `EMAIL`

Send Email — Send an email from your app

Fields common to every step: `id`, `type`, `parent` (id of the previous step or `null`), `conditions` (optional).

## Fields

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `recipientEmails` | DynamicString |  |  | Recipient Email |
| `senderName` | DynamicString |  |  | Sender Name |
| `senderEmail` | DynamicString |  |  | Sender Email |
| `subject` | DynamicString |  |  | Subject |
| `body` | RichTextEditor |  |  | Body |

## Real examples

```json
{
 "id": 1,
 "body": "<p>Hello {{ user.first_name }}</p>",
 "type": "EMAIL",
 "parent": null,
 "subject": "Gallery test",
 "senderName": "Northwind",
 "recipientEmails": "{{ user.email }}"
}
```
