# Block `Chatbot`

`componentId: "Chatbot"` — 11 properties in the editor panel.

## Properties

| Property | Editor control | Default | Values | Notes |
|---|---|---|---|---|
| `systemPrompt` | TextArea |  |  | System Prompt · Set the initial context or behavior for the assistant. |
| `initialMessage` | TextArea |  |  | Initial Message · Set an initial message to start the conversation. |
| `placeholder` | Input | `"Type a message..."` |  | Input Placeholder · Placeholder text for the user input field. |
| `sendButtonText` | Input | `"Send"` |  | Send Button Text · Text for the send button. |
| `assistantName` | Input | `"Assistant"` |  | Assistant Name · Name displayed for the assistant in the chat. |
| `userName` | Input | `"You"` |  | User Name · Name displayed for the user in the chat. |
| `showTimestamps` | Switch | `true` |  | Show Timestamps · Toggle to show or hide timestamps for messages. |
| `chatHistoryLimit` | Input | `0` |  | Chat History Limit · Maximum number of messages to display (0 for unlimited). |
| `textColor` | ColorPicker | `"#000000"` |  | Text Color · Default text color for messages. |
| `assistantBubbleColor` | ColorPicker | `"#EDEDED"` |  | Assistant Bubble Color · Background color for the assistant's messages. |
| `userBubbleColor` | ColorPicker | `"#E5F2FF"` |  | User Bubble Color · Background color for the user's messages. |

## Real examples

```json
{
 "id": 4,
 "label": "Chatbot",
 "rowSpan": 1,
 "columnSpan": 4,
 "componentId": "Chatbot",
 "layoutParent": null,
 "systemPrompt": "You answer questions about Northwind Studio's services. Fictional company.",
 "assistantName": "Northwind assistant",
 "initialMessage": "Hi! Ask me about our services."
}
```
