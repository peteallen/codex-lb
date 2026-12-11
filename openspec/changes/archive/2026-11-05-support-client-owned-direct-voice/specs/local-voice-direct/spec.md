## MODIFIED Requirements

### Requirement: Calls retain bounded ownership and upstream destinations

Call creation MUST send the original bounded body to `https://chatgpt.com/backend-api/codex/realtime/calls` exactly once. Successful responses MUST have a supported root-relative or OpenAI-hosted HTTPS Location with the exact `/v1/realtime/calls/{call_id}` path before being returned. The adapter MUST retain a bounded, expiring, memory-only binding scoped to the local key and primary account and permit only one pending or active attachment per call. Attachments MUST connect to `wss://api.openai.com/v1/live/{call_id}`, preserving the remaining raw query string and rejecting query `call_id`. HTTP and WebSocket redirects MUST NOT be followed.

For a call with no local binding, the adapter MUST permit an authenticated native client to attempt attachment using only the installed ChatGPT identity. It MUST reserve capacity before connecting, upgrade the downstream only after the fixed upstream accepts the connection and subprotocol, and remove the provisional binding on failed or cancelled setup. Existing binding conflicts MUST NOT be retried as unbound calls or under another identity. Pending attachments and creations MUST share the bounded call capacity.

#### Scenario: Successful call attaches

- **WHEN** OpenAI returns a valid successful call response
- **THEN** the status, body, Location, and allowed headers are returned without reinterpretation
- **AND** the sideband for that bound call authenticates as the same account

#### Scenario: Client creates its own call

- **WHEN** an authenticated native client attaches a call with no local binding
- **THEN** the adapter attempts the fixed upstream sideband with its pinned identity
- **AND** only a successful upstream connection permits the downstream upgrade and retained binding
- **AND** the adapter does not create or replay a call

#### Scenario: Unsafe or unknown call

- **WHEN** a successful call response has no valid Location, or an existing attachment binding is expired, cross-key, cross-account, pending, or active
- **THEN** the operation fails without exposing or replaying the created call or attaching another identity

#### Scenario: Upstream rejects an unbound call

- **WHEN** a provisional attachment is denied, redirected, fails protocol validation, times out, or is cancelled
- **THEN** the adapter closes owned sockets and removes the provisional binding
- **AND** a denial response exposes only the fixed failure category and safe status

#### Scenario: Concurrent client-created calls

- **WHEN** an unbound attachment is pending
- **THEN** another attachment for that call fails before opening a second upstream connection
- **AND** new creations or attachments fail before reaching upstream when shared call capacity is exhausted
