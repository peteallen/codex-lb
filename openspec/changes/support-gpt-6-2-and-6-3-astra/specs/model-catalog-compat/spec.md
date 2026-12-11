## MODIFIED Requirements

### Requirement: Dashboard model metadata exposes supported reasoning efforts

When serving `GET /api/models`, the system MUST expose the supported reasoning efforts advertised by each public model catalog entry. The response MUST include extended upstream-supported efforts such as `max`, `ultra`, and `persistent` instead of filtering them out.

#### Scenario: Dashboard model list exposes GPT-6.3 Astra persistent reasoning effort

- **WHEN** the model catalog contains `gpt-6.3-astra` with supported efforts `low`, `medium`, `high`, `xhigh`, `max`, `ultra`, and `persistent`
- **AND** a client calls `GET /api/models`
- **THEN** the `gpt-6.3-astra` entry's `supportedReasoningEfforts` includes `persistent`
- **AND** `defaultReasoningEffort` reflects the catalog default
