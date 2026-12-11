## ADDED Requirements

### Requirement: File-pinned routing covers audio and video file references

When extracting file-owner account pins from Responses API or compact inputs, the proxy MUST treat `input_audio` and `input_video_reference` items carrying a non-empty `file_id` identically to `input_file` and `input_image` references across top-level input items, message content parts, and tool-output items. File-pinned audio and video requests MUST NOT route across accounts away from the uploading account.

#### Scenario: Audio file reference pins the request to the uploading account

- **WHEN** a Responses request includes a user content part `{"type": "input_audio", "file_id": "file_audio_123"}`
- **THEN** `extract_input_file_ids` returns `{"file_audio_123"}`
- **AND** file-owner resolution pins the request to the account that uploaded `file_audio_123`

#### Scenario: Video reference item pins the request to the uploading account

- **WHEN** a Responses request includes a user content part `{"type": "input_video_reference", "execution": "server", "file_id": "file_video_456"}`
- **THEN** `extract_input_file_ids` returns `{"file_video_456"}`
- **AND** file-owner resolution pins the request to the account that uploaded `file_video_456`

### Requirement: Client-plane persistent reasoning effort maps to wire-safe disabled effort

When a request or enforced policy supplies the client-plane reasoning effort `persistent`, the proxy MUST rewrite `reasoning.effort` to `"disabled"` before sending the upstream payload, matching `openai/codex` (`ModelInfo::resolve_reasoning_effort`). When `ultra` is aliased for a model whose catalog metadata advertises a valid `multi_agent_reasoning_effort` (for example `"xhigh"` on `gpt-6.3-astra`), the proxy MUST resolve `ultra` to that advertised effort and otherwise fall back to `"max"`.

#### Scenario: Persistent reasoning effort aliases to disabled on the wire

- **WHEN** a request or API-key enforcement sets `reasoning.effort` to `"persistent"`
- **THEN** the outbound upstream payload carries `reasoning.effort == "disabled"`

#### Scenario: Model-advertised multi-agent effort resolves ultra on the wire

- **WHEN** `gpt-6.3-astra` advertises `multi_agent_reasoning_effort: "xhigh"` in the model registry
- **AND** a request sets `reasoning.effort` to `"ultra"`
- **THEN** the outbound upstream payload carries `reasoning.effort == "xhigh"`
