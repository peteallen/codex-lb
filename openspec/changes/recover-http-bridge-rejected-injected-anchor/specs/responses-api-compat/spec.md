## ADDED Requirements

### Requirement: HTTP bridge replays the client's full resend when upstream rejects a proxy-injected anchor
When the HTTP bridge injects a `previous_response_id` (session-level or durable reattach) into a request whose client payload is a full resend, and upstream rejects that anchor with `previous_response_not_found`, the service MUST treat the anchor as an unusable optimization. It MUST clear the durable response anchor and quarantine the bridge session key, so that later full-resend requests on that key are sent unanchored on a fresh session and the session that received the rejection is not reused, until a completed response clears the quarantine. When the rejection is attributable to that single request, the service MUST also replay the client's original payload without `previous_response_id` once, on the same account, before reporting any failure, and MUST NOT re-send the rejected anchor on that replay. This requirement MUST NOT apply to a `previous_response_id` supplied by the client or to a delta-only payload; those requests keep their existing recovery or fail-closed behavior.

#### Scenario: injected anchor rejected on a full resend is replayed unanchored
- **GIVEN** an HTTP bridge Codex session has completed a response and recorded its input context
- **AND** the client sends a full resend that extends that context and carries no `previous_response_id`
- **AND** the bridge trims the stored prefix and injects the last completed response id
- **WHEN** upstream answers `previous_response_not_found` before `response.created`
- **THEN** the bridge replays the client's complete original input without `previous_response_id` on the same account
- **AND** the client receives the completed response rather than `stream_incomplete`

#### Scenario: the rejecting session is not reused
- **GIVEN** upstream rejected a proxy-injected anchor with `previous_response_not_found`
- **WHEN** the next full-resend request for the same bridge key arrives before any response has completed
- **THEN** the request does not attach to the session that received the rejection
- **AND** it is sent without `previous_response_id` and with its complete input

#### Scenario: a completed response restores anchoring
- **GIVEN** the bridge key is quarantined after a rejected injected anchor
- **WHEN** a response completes on that key
- **THEN** the quarantine is cleared
- **AND** later full-resend requests may be anchored to the new response id again

#### Scenario: client-supplied anchors keep existing behavior
- **GIVEN** the client supplied `previous_response_id` itself
- **WHEN** upstream answers `previous_response_not_found`
- **THEN** the bridge follows the existing previous-response rebind or fail-closed path
- **AND** it does not replay the request without the anchor on the strength of this requirement
