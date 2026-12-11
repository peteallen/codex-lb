## ADDED Requirements

### Requirement: Dashboard reasoning-effort schemas and pickers support persistent mode

The dashboard frontend schemas, API-key create/edit dialogs, automation schemas/dialogs, and localization bundles (`en`, `ko`, `zh-CN`) MUST accept, render, and submit the `persistent` reasoning effort advertised by `gpt-6.3-astra`.

#### Scenario: Frontend model and API-key schemas accept persistent effort

- **WHEN** `GET /api/models` returns `supportedReasoningEfforts` containing `"persistent"`
- **THEN** `ModelsResponseSchema` parses the payload without validation errors
- **AND** API-key and automation forms allow selecting and saving `"persistent"`
