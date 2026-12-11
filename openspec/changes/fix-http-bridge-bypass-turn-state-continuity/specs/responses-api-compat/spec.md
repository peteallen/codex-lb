## ADDED Requirements

### Requirement: HTTP bridge bypass omits synthetic downstream turn-state headers

When an HTTP `/v1/responses` or `/backend-api/codex/responses` request bypasses the HTTP responses session bridge (`input_image`, `image_generation`, oversized payload, or inline compaction trigger), the proxy MUST NOT synthesize or emit a new `x-codex-turn-state` response header. Client-supplied `x-codex-turn-state` request headers MUST still reach continuity resolution unchanged, and non-streaming responses MUST still preserve real upstream `response.metadata` turn-state headers.

#### Scenario: Image-capable HTTP request bypasses bridge without emitting synthetic turn-state

- **GIVEN** the HTTP responses session bridge is enabled
- **AND** a Codex session is pinned via `session_id` to Account A
- **WHEN** the client sends a streaming `/backend-api/codex/responses` request containing an `input_image` and no `x-codex-turn-state` header
- **THEN** the request bypasses the HTTP bridge and routes to Account A
- **AND** the HTTP response omits `x-codex-turn-state`
- **AND** a subsequent image-bearing request with the same `session_id` remains on Account A without creating a synthetic `http_turn_*` sticky session

#### Scenario: Non-streaming image-capable `/v1/responses` request omits synthetic turn-state

- **GIVEN** the HTTP responses session bridge is enabled
- **WHEN** the client sends a non-streaming `/v1/responses` request containing an `input_image` and no `x-codex-turn-state` header
- **THEN** the request bypasses the HTTP bridge
- **AND** the HTTP response omits any proxy-synthesized `x-codex-turn-state` header

#### Scenario: Oversized payload or inline compaction bypass omits synthetic turn-state

- **GIVEN** the HTTP responses session bridge is enabled
- **WHEN** an HTTP Responses request bypasses the bridge because its serialized payload exceeds the WebSocket payload budget or because it executes an inline compaction trigger
- **THEN** the HTTP response omits any proxy-synthesized `x-codex-turn-state` header

### Requirement: Session-header-only durable rows do not override explicit unanchored turn-state owners

When an unanchored HTTP bridge request (`previous_response_id` and `conversation` absent) carries an explicit `x-codex-turn-state` that misses durable turn-state aliases and matches a durable row solely via `session_header`, the service MUST isolate the request on a `turn_state_header` session without enforcing that row's account if the row's model is incompatible or conflicts with a non-abandoned hard `sticky_sessions` owner for that `x-codex-turn-state`.

#### Scenario: Post-compaction turn with turn-state on Account B recovers despite closed cross-model session-header row on Account A

- **GIVEN** a closed `gpt-5.6-luna` durable HTTP bridge row exists for a `session_header` alias on Account A
- **AND** `sticky_sessions` holds a hard `codex_session` mapping for `x-codex-turn-state = http_turn_split` on Account B
- **WHEN** a `gpt-6.3-astra` request arrives at `/backend-api/codex/responses` with `x-codex-turn-state: http_turn_split`, the same `session_id` / `prompt_cache_key`, and no `previous_response_id` or `conversation`
- **THEN** the proxy creates a `turn_state_header` bridge session on Account B without failing with `continuity_owner_conflict`
- **AND** a follow-up request carrying the same `x-codex-turn-state` and `session_id` reuses that Account B `turn_state_header` bridge session

#### Scenario: Same-model WebSocket-to-HTTP fallback honors hard turn-state owner over closed session-header row

- **GIVEN** a closed durable HTTP bridge row for the same model exists for a `session_header` alias on Account A
- **AND** `sticky_sessions` holds a hard `codex_session` mapping for `x-codex-turn-state = turn_ws_fallback` on Account B
- **WHEN** an unanchored HTTP request for the same model arrives with `x-codex-turn-state: turn_ws_fallback` and that `session_id`
- **THEN** the proxy discards the stale `session_header` lookup and opens a `turn_state_header` bridge session on Account B without injecting Account A's response anchor

### Requirement: Owned turn-state durable lanes supersede closed or incompatible-model session-header aliases

When `lookup_request_targets` resolves all turn-specific aliases to one owned `turn_state_header` row and only `session_header` conflicts, it MUST return that `turn_state_header` row if every conflicting `session_header` row is closed or has an explicitly incompatible model. Active same-model `session_header` conflicts, non-replay `internal_unanchored_parallel` conflicts, ownerless rows, and turn-state vs. previous-response conflicts MUST still fail closed.

#### Scenario: Owned turn-state row supersedes closed or cross-model session-header alias on follow-up

- **GIVEN** a `turn_state_header` durable row on Account B and a closed or incompatible-model `session_header` durable row on Account A
- **WHEN** `lookup_request_targets` resolves both aliases on a follow-up request
- **THEN** it returns the Account B `turn_state_header` durable row

#### Scenario: Active same-model session-header or explicit previous_response_id conflict still fails closed

- **GIVEN** an active same-model `session_header` durable bridge row on Account A and a `turn_state_header` durable bridge row on Account B
- **WHEN** `lookup_request_targets` resolves both aliases
- **THEN** it fails closed with `continuity_owner_conflict`
- **WHEN** a request carries both a `previous_response_id` owned by Account A and an `x-codex-turn-state` hard-pinned to Account B
- **THEN** it fails closed with `continuity_owner_conflict`
