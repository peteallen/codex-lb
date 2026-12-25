## ADDED Requirements

### Requirement: Preserve context when switching Codex transports
A WebSocket continuation MUST NOT send previous_response_id to upstream HTTP. A complete resend MUST be established by matching a known complete prefix before dropping a client anchor. An unknown, interrupted or partial anchor MUST NOT justify a fresh replay. Native clients MUST receive previous_response_not_found when a fresh transcript is needed. Denied injected anchors MUST be retired. An idle native connection losing completed upstream state MUST signal reconnect. Developer messages MUST stay in input on chained turns.

#### Scenario: HTTP-created anchor
- **WHEN** the client continues an HTTP-created response with only new input
- **THEN** the proxy requests full history before dispatch and releases the reservation

#### Scenario: Complete history
- **WHEN** the supplied transcript proves the full context on the same owner
- **THEN** HTTP can receive it intact without an anchor

#### Scenario: Unknown context
- **WHEN** two new messages reference an unknown response
- **THEN** they cannot be replayed alone

#### Scenario: Lost connection
- **WHEN** a completed native socket loses its idle upstream
- **THEN** the client receives reconnect code 1012

#### Scenario: Controlled interruption
- **WHEN** a generation is interrupted
- **THEN** the request log shows cancellation and keeps partial usage

### Requirement: Oversized tool outputs require full history before HTTP dispatch

The proxy MUST NOT dispatch an oversized anchored tool-output delta to HTTP.
If the original untrimmed request proves the full history and the exact owner
is resolved, the proxy MAY send that original input without the anchor to the
same owner. Otherwise it MUST release the reservation, retire a matching
WebSocket anchor that could re-trim the resend, and signal continuity loss.
It MUST NOT replay a dispatched or visible turn.

#### Scenario: Oversized tool output refers to an earlier call

- **WHEN** an oversized anchored tool output lacks its matching call
- **THEN** native Codex receives `previous_response_not_found` before any dispatch
- **AND** an ordinary public WebSocket client receives `stream_incomplete`
- **AND** a complete unanchored retry can proceed without automatic re-trimming

#### Scenario: File conflicts with the response owner

- **WHEN** the complete transcript includes a file belonging to a different account
- **THEN** the request fails without upstream dispatch and the reservation is released

## MODIFIED Requirements

### Requirement: WebSocket full-resend previous-response misses retry without stale anchor
When a direct WebSocket `response.create` request includes both `previous_response_id` and a self-contained full resend payload that matches a complete stored input prefix for that exact response in scope, the service MUST retain a safe replay body without `previous_response_id`. If upstream rejects the anchor with `previous_response_not_found` before `response.created`, the service MUST reconnect and replay the retained full payload as a fresh turn instead of forwarding the raw upstream invalid-request error. A payload that only carries incremental tool outputs for tool calls that are not also present in the same request is not self-contained and MUST NOT be replayed as a fresh turn without `previous_response_id`.

#### Scenario: full-resend WebSocket follow-up loses just-completed anchor
- **WHEN** a WebSocket `/v1/responses` or `/backend-api/codex/responses` follow-up has `previous_response_id`
- **AND** the request payload also carries a complete matching prefix and all referenced tool calls
- **AND** upstream emits `previous_response_not_found` before assigning a response id
- **THEN** the service reconnects the upstream WebSocket
- **AND** it replays the same request without `previous_response_id`
- **AND** the downstream client receives the recovered response events, not the raw `previous_response_not_found` error

#### Scenario: output-only WebSocket tool delta is not replayed as a fresh turn
- **WHEN** a WebSocket `/v1/responses` or `/backend-api/codex/responses` follow-up has `previous_response_id`
- **AND** the request payload carries `function_call_output`, `custom_tool_call_output`, or `apply_patch_call_output` items without their matching tool-call items in the same payload
- **AND** upstream emits `previous_response_not_found` before assigning a response id
- **THEN** the service MUST NOT replay that payload as a fresh turn without `previous_response_id`
- **AND** the downstream client receives a retryable continuity failure rather than a fabricated fresh turn

### Requirement: Responses Lite signaling is derived from the normalized body

The service MUST accept Responses and compact requests that include
`X-OpenAI-Internal-Codex-Responses-Lite`, but MUST remove that inbound header
case-insensitively before generic upstream-header forwarding. The service MUST
NOT strip unrelated OpenAI SDK telemetry headers solely because they start with
`x-openai-`.

When an input array contains an item with `type = "additional_tools"`,
instruction normalization MUST leave the entire input array and top-level
`instructions` field unchanged. In particular, neither the tool item nor an
adjacent developer instructions message may be extracted from the native Lite
input prefix. The presence of the `additional_tools` item in the normalized
input array MUST be the authoritative signal that the request uses Responses
Lite.

If compact-request size handling trims oversized conversation history, it MUST
retain the `additional_tools` item and its immediately following developer
instructions message. The resulting compact payload MUST therefore retain the
body signal needed to synthesize the canonical Lite header.

For a Responses Lite body, upstream HTTP Responses and compact requests MUST
include the canonical `x-openai-internal-codex-responses-lite: true` header.
Upstream websocket handshakes MUST omit that header and each websocket
`response.create` body MUST instead include
`client_metadata.ws_request_header_x_openai_internal_codex_responses_lite = "true"`.
For a non-Lite HTTP body, the proxy MUST omit the synthesized HTTP header. A
websocket marker on an incremental frame without the full Lite input prefix MAY
remain only when the same request continuity state previously received
`response.created` for a Lite request derived from `additional_tools` using the
same effective upstream model, and the frame's `previous_response_id` references
the response ID recorded by the most recent such Lite acceptance. A frame
without a `previous_response_id`, or one referencing any other response, MUST
NOT receive trusted Lite treatment. The recorded acceptance ID MUST be the
response ID exposed downstream: when a transparent replay suppresses its
`response.created` and keeps rewriting events to the originally visible
response ID, Lite continuity records that visible ID rather than the hidden
upstream replay ID. The effective model comparison MUST occur
after alias normalization and API-key enforcement, and a merely prepared request
MUST NOT establish or clear trusted Lite continuity. Trusted state MUST update
in upstream request-acceptance order rather than terminal-event completion
order, and acceptance of a non-Lite request MUST NOT clear previously recorded
Lite continuity.
An accepted `generate = false` prewarm derived from an `additional_tools` prefix
MUST establish the same trusted continuity because a later request MAY reuse its
response ID without repeating that prefix.
A transparent fresh full-resend replay that clears `previous_response_id` (for
example after an upstream previous-response miss) severs that linkage, so the
replayed request MUST NOT carry the reserved marker unless its own input
contains the `additional_tools` prefix. Acceptance of such a replay MUST
reflect the replayed body: a marker-stripped replay MUST NOT be recorded as a
Lite acceptance (later frames referencing the replay's response ID are not
trusted), while a replay whose input retains the `additional_tools` prefix
MUST re-establish trusted Lite continuity.
Otherwise, the proxy MUST strip the reserved client-metadata marker. The
HTTP-to-websocket bridge MUST preserve its internally derived canonical marker
when it trims an already-stored input prefix or rebuilds the request during
forwarding or retry, even if the remaining input delta has no `additional_tools`
item.

#### Scenario: Instruction normalization preserves Lite tools and tool history

- **WHEN** a request input contains an `additional_tools` item, developer text,
  custom tool calls, and `custom_tool_call_output` items
- **THEN** top-level `instructions` remains unchanged
- **AND** the developer text, `additional_tools`, custom calls, and outputs all
  remain in their original input order

#### Scenario: HTTP and compact synthesize Lite only from the body

- **WHEN** a normalized HTTP Responses or compact payload contains an
  `additional_tools` input item
- **THEN** the upstream request includes
  `x-openai-internal-codex-responses-lite: true`
- **AND** the original inbound Lite header value is not forwarded verbatim

#### Scenario: Compact trimming retains the Lite prefix

- **GIVEN** an oversized Responses Lite compact input whose tool bundle exceeds
  the normally retained head budget
- **WHEN** compact size handling trims conversation history
- **THEN** the `additional_tools` item and adjacent developer instructions stay
  in their original order
- **AND** the upstream compact request includes the canonical Lite header

#### Scenario: Websocket uses a per-request Lite marker

- **WHEN** a websocket `response.create` payload contains an `additional_tools`
  input item
- **THEN** the upstream websocket handshake omits the Lite header
- **AND** the forwarded `response.create` payload contains the canonical
  per-request Lite client-metadata marker

#### Scenario: HTTP bridge trimming preserves Lite metadata

- **GIVEN** an HTTP Responses Lite request whose stored input prefix contains
  the `additional_tools` item
- **WHEN** the HTTP-to-websocket bridge trims that prefix and forwards only the
  new input delta
- **THEN** the forwarded `response.create` payload still contains the canonical
  per-request Lite client-metadata marker

#### Scenario: Incremental websocket marker requires trusted Lite continuity

- **GIVEN** a websocket request received `response.created` after establishing
  Lite mode from an `additional_tools` prefix for its effective upstream model
- **WHEN** a later same-model incremental frame contains the canonical marker,
  omits the already-known prefix, and its `previous_response_id` references the
  accepted Lite response
- **THEN** the forwarded frame retains the canonical marker
- **BUT WHEN** a request for another model supplies that marker without a Lite
  prefix or trusted same-model continuity
- **THEN** the proxy strips the marker
- **BUT WHEN** a same-model frame supplies that marker without a
  `previous_response_id`, or with one referencing a response other than the
  accepted Lite response
- **THEN** the proxy strips the marker
- **AND** the recorded Lite continuity remains available to later frames that
  do reference the accepted Lite response

#### Scenario: Suppressed-created replay keeps Lite continuity on the visible id

- **GIVEN** a Lite websocket request whose `response.created` was already sent
  downstream when the upstream connection is lost
- **WHEN** the proxy transparently replays the request, suppresses the new
  `response.created`, and rewrites downstream events to the original visible
  response id
- **THEN** a later same-model marker-only frame whose `previous_response_id`
  references the visible response id keeps the trusted marker
- **BUT WHEN** a frame references the hidden upstream replay id instead
- **THEN** the proxy strips the marker

#### Scenario: Fresh replay of a trusted incremental frame drops the marker

- **GIVEN** a trusted marker-only incremental websocket frame whose
  self-contained input proves the full stored prefix and permits fresh replay
- **WHEN** upstream reports the referenced previous response as not found and
  the proxy replays the request without `previous_response_id`
- **THEN** the replayed request omits the reserved client-metadata marker
- **AND** the accepted replay is not recorded as a Lite acceptance, so a later
  same-model frame carrying the marker with `previous_response_id` referencing
  the replay's response is not trusted and has its marker stripped
- **BUT WHEN** the replayed input itself contains the `additional_tools` prefix
- **THEN** the replayed request retains the canonical marker
- **AND** the accepted replay re-establishes trusted Lite continuity for later
  frames referencing its response ID

#### Scenario: Accepted Lite prewarm authorizes incremental reuse

- **GIVEN** a same-model Lite prewarm containing `additional_tools` receives
  `response.created`
- **WHEN** Codex reuses that response ID in a later frame with the canonical
  marker but without the already-sent Lite prefix
- **THEN** the forwarded frame retains the canonical marker whether its input
  delta is empty or contains new user input

#### Scenario: Stale inbound headers do not enable a non-Lite request

- **WHEN** an HTTP request has no `additional_tools` input item but includes an
  inbound Lite header
- **THEN** the upstream HTTP request omits the Lite signal
- **AND** existing Codex continuity and unrelated OpenAI telemetry headers are
  preserved

### Requirement: Non-message system and developer input items are preserved

When normalizing Responses or compact request `input`, the service MUST only
hoist `system` instruction messages, meaning system-role items
whose `type` is omitted or `"message"` — into the top-level `instructions`
field. Developer messages MUST remain in input in their original order.
Any `system`/`developer`-role input item carrying any other `type`
value, including item types the service does not model, MUST be forwarded
upstream unchanged and in its original input position. This preservation MUST
hold both when the request is validated and when the request is serialized for
upstream delivery, and it exempts the item from input sanitization: keys such
as `reasoning_content`, `reasoning_details`, `tool_calls`, and `function_call`
MUST NOT be stripped from a preserved item. When compact requests exceed the
upstream input budget and
the service trims the input middle, preserved non-message `system`/`developer`
items MUST be treated as trim anchors and retained in the trimmed payload
rather than replaced by the trim marker. When a non-message
`system`/`developer` item is preserved and the request carries no top-level
`instructions` and no hoistable instruction messages, the service MUST default
`instructions` to the empty string so the request still validates and
forwards. Requests whose input contains an `additional_tools` item remain
governed by the Responses Lite rule that leaves the entire input array and
top-level `instructions` unchanged.

#### Scenario: unknown non-message developer input item survives normalization

- **WHEN** a Responses or compact request `input` contains a typed, non-message
  item such as `{"type": "future_directive", "role": "developer", ...}`
  alongside developer instruction messages and user messages
- **THEN** the developer instruction messages stay in `input`
- **AND** the `future_directive` item remains in `input` unchanged, in its
  original position
- **AND** the upstream-serialized payload retains the item unchanged

#### Scenario: preserved directive keeps reasoning and tool-call keys

- **WHEN** a Responses or compact request `input` contains a typed,
  non-message `system`/`developer` item carrying keys the interleaved
  reasoning sanitizer strips from message items (such as
  `reasoning_content`, `reasoning_details`, `tool_calls`, or `function_call`)
- **THEN** the item is retained byte-identical after validation
- **AND** the upstream-serialized payload retains the item byte-identical

#### Scenario: directive-only request without instructions still validates

- **WHEN** a Responses or compact request omits top-level `instructions` and
  its `input` contains only a typed, non-message `system`/`developer` item
  (such as `{"type": "future_directive", "role": "developer", ...}`) alongside
  user messages
- **THEN** the request validates with `instructions` defaulted to `""`
- **AND** the directive item remains in `input` unchanged, including in the
  upstream-serialized payload

#### Scenario: preserved directive survives compact input trimming

- **WHEN** a compact request is large enough to trigger upstream input
  trimming and its input middle contains a typed, non-message
  `system`/`developer` item such as
  `{"type": "future_directive", "role": "developer", ...}`
- **THEN** the trimmed upstream payload retains the item unchanged
- **AND** the item is not replaced by the trim marker

#### Scenario: typeless system messages keep hoisting behavior

- **WHEN** an OpenAI-compatible client sends `input` containing
  `{"role": "system", "content": "sys"}` without a `type` field
- **THEN** that item is hoisted into `instructions` as before

### Requirement: Oversized response.create payloads are slimmed or rejected fail-fast before upstream send
When the service prepares a Responses `response.create` request, it MUST measure
the serialized outbound request size before sending it to the upstream WebSocket.
If the payload exceeds the upstream WebSocket budget, the service MUST first
attempt to slim only the historical portion of `input` that precedes the most
recent user turn: historical inline images MUST be replaced with textual
omission notices, and oversized historical tool outputs MUST be replaced with
textual omission notices that preserve the item in sequence.

For a downstream Responses WebSocket request that still exceeds the budget,
the service MUST send a complete unanchored resend with nonempty input and
no conversation over upstream HTTP before any WebSocket dispatch. It MUST
preserve that input. A client tool-output delta or an exact HTTP continuation
MUST follow the full-history checks below. A proxy-injected anchor MUST NOT
enable fallback. Other oversized requests MUST fail locally with status 400,
code `payload_too_large`, type `invalid_request_error` and param `input`.

#### Scenario: Historical inline artifacts are slimmed and the latest user turn is preserved
- **WHEN** a Responses request exceeds the upstream websocket budget because historical inline images or historical oversized tool outputs dominate the serialized `input`
- **AND** replacing those historical artifacts with omission notices reduces the serialized request below budget
- **THEN** the service forwards the slimmed `response.create` upstream
- **AND** it preserves the most recent user turn unchanged

#### Scenario: Image-heavy complete resend continues over HTTP

- **GIVEN** a Responses WebSocket request has no `previous_response_id`, has
  no nonblank `conversation`, and has a non-empty input list
- **AND** its complete input includes inline screenshots from tool outputs
- **AND** its final projected wire body exceeds the WebSocket budget
- **WHEN** the client sends the request
- **THEN** the service sends the complete input over upstream HTTP
- **AND** it does not open an upstream WebSocket for that request
- **AND** the client receives ordinary response events on the same downstream
  WebSocket
- **AND** the service does not write an oversized-request rejection dump

#### Scenario: HTTP Responses route fails locally with 400 when the payload still exceeds budget
- **WHEN** an HTTP `/v1/responses` or `/backend-api/codex/responses` request still exceeds the upstream websocket budget after historical slimming
- **THEN** the service returns HTTP `400`
- **AND** the error envelope code is `payload_too_large`
- **AND** the error envelope type is `invalid_request_error`
- **AND** the error envelope param is `input`
- **AND** the service MUST NOT allocate or reuse an upstream websocket bridge session for that request

#### Scenario: Ineligible Websocket Responses route fails locally with a status-400 error event
- **WHEN** a websocket `/v1/responses` or `/backend-api/codex/responses` request still exceeds the upstream websocket budget after historical slimming
- **AND** it is not eligible for an upstream-HTTP fallback
- **THEN** the service emits a websocket error event with `"type": "error"` and `"status": 400`
- **AND** the error envelope code is `payload_too_large`
- **AND** the error envelope type is `invalid_request_error`
- **AND** the error envelope param is `input`
- **AND** the service MUST NOT connect the upstream websocket for that request

#### Scenario: Conversation-backed request remains owner-bound

- **GIVEN** an oversized Responses WebSocket request carries a nonblank
  `conversation`
- **WHEN** it remains over budget after historical slimming
- **THEN** the service returns `payload_too_large`
- **AND** it does not relay that stored-object continuation over HTTP

#### Scenario: Ineligible anchored non-tool request remains fail-closed

- **GIVEN** an oversized Responses WebSocket request carries a client-supplied
  `previous_response_id` that does not identify an HTTP-created response
  and a non-empty input list containing a non-tool item
- **WHEN** it remains over budget after historical slimming
- **THEN** the service returns `payload_too_large`
- **AND** it does not open an upstream WebSocket or relay over HTTP

### Requirement: WebSocket continuity respects the transport that created the response

The service MUST record whether the latest response in WebSocket continuity was
created by upstream WebSocket or upstream HTTP. It MUST use only a
WebSocket-created response as a proxy-injected anchor on a later unanchored
request. When a client-supplied `previous_response_id` exactly matches the
latest HTTP-created response for the same continuity scope, the service MUST
require a proven full transcript even for a small continuation. The service
MUST omit the anchor on upstream HTTP, preserve the resolved owner and all
file constraints, and fail closed if it cannot establish any of them.

Only an exact normalized upstream transport value of `http` may select this
persisted-provenance path. Legacy rows whose upstream transport is `NULL`,
WebSocket-created rows, and rows containing an unrecognized transport value
MUST NOT be inferred as HTTP; their continuations remain on the ordinary
WebSocket path and remain subject to its frame-size limit.

After a WebSocket-downstream, HTTP-upstream response completes successfully,
the service MUST publish its account and HTTP transport provenance to the
API-key-scoped owner cache before starting request-log persistence. It MUST
wait for that tracked persistence attempt before forwarding the held terminal
frame, while preserving the completed terminal if the observational log write
itself fails. A successful persistence commit MUST let a fresh service instance
identify the transport and require the same proof after restart.

#### Scenario: Matching HTTP continuation remains on HTTP

- **GIVEN** a known HTTP response and an available owner in scope
- **WHEN** the client provides the complete matching transcript and that response ID
- **THEN** the same owner receives the complete input over HTTP without the ID
- **AND** the proxy does not open a WebSocket for the continuation

#### Scenario: Matching HTTP delta requires a complete resend

- **GIVEN** the latest response for a WebSocket continuity scope completed over
  upstream HTTP
- **WHEN** the client sends a small continuation with that exact
  `previous_response_id`
- **THEN** the service requests a full resend for delta-only input
- **AND** it never sends that anchor to upstream HTTP
- **AND** it does not open or reuse an upstream WebSocket for that request

#### Scenario: A different client anchor is not forced onto HTTP

- **GIVEN** the latest response completed over upstream HTTP with response ID
  `A`
- **WHEN** the client sends a continuation with a client-supplied
  `previous_response_id` of `B`
- **AND** `B` does not equal `A`
- **THEN** the service does not classify the request as a continuation of the
  HTTP-created response
- **AND** absent another fallback eligibility condition, it follows the
  ordinary upstream WebSocket path

#### Scenario: Matching WebSocket continuation remains on WebSocket

- **GIVEN** the latest response completed over upstream WebSocket with response
  ID `A`
- **WHEN** the client sends a continuation with `previous_response_id` of `A`
- **THEN** the service preserves the client-supplied anchor
- **AND** it sends the continuation over the upstream WebSocket
- **AND** it does not relay the request over upstream HTTP

#### Scenario: Missing or unknown transport provenance is never inferred as HTTP

- **GIVEN** a persisted response owner record exactly matches a client-supplied
  `previous_response_id`
- **AND** its upstream transport is legacy `NULL` or an unrecognized value
- **WHEN** the client sends a continuation within the WebSocket frame budget
- **THEN** the service follows the ordinary upstream WebSocket path
- **AND** it does not relay the request over upstream HTTP
- **WHEN** the same non-tool continuation exceeds the WebSocket frame budget
- **THEN** the service returns `payload_too_large`
- **AND** it still does not relay the request over upstream HTTP

#### Scenario: HTTP completion is not injected into an unanchored resend

- **GIVEN** the latest response completed over upstream HTTP
- **WHEN** the client sends a complete resend without `previous_response_id`
- **THEN** the service does not inject the HTTP-created response ID
- **AND** an oversized resend remains eligible for the unanchored HTTP fallback

#### Scenario: HTTP provenance is immediate and restart-resilient

- **GIVEN** a WebSocket-downstream response completes over upstream HTTP with
  response ID `A` on account `X`
- **WHEN** a different session using the same API-key scope immediately
  continues `A`
- **THEN** the owner cache identifies `X` and HTTP as the upstream transport
  before request-log persistence can race that continuation
- **AND** the service does not send `A` over an upstream WebSocket
- **WHEN** a fresh service instance resolves `A` after the successful terminal
  persistence commit
- **THEN** the request log identifies `X` and HTTP as its durable provenance

## REMOVED Requirements

### Requirement: An oversized current tool-output turn falls back to upstream HTTP

**Reason** Upstream HTTP rejects stored response IDs.
**Migration** Send a full transcript after the continuity signal.
