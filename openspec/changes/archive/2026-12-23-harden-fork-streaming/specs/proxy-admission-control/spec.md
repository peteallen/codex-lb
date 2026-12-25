## ADDED Requirements

### Requirement: Bounded streaming under cancellation and consumer stalls
The streaming HTTP client's upstream WebSocket path MUST bound concurrent
response.create serialization to four frame budgets. It MUST reserve bytes
before wire serialization and release them before socket cleanup on every exit. A paused bridge reader MUST have bounded buffering and MUST NOT block unrelated turns. AnyIO MUST be at least 4.14. Deferred cleanup MUST survive repeated cancellation without spinning. Source timeouts MUST propagate through SSE keepalives.

#### Scenario: Consumer stalls
- **WHEN** pending delivery exhausts capacity
- **THEN** the affected stream fails explicitly and other producers can progress

#### Scenario: Source failure
- **WHEN** the source raises TimeoutError
- **THEN** no heartbeat replaces it

#### Scenario: Cancellation while waiting
- **WHEN** a queued waiter is cancelled at handoff
- **THEN** later waiters progress and cleanup finishes

#### Scenario: Concurrent large creates exhaust the budget
- **WHEN** one more request would exceed the process allowance
- **THEN** the client gets a local 429 with `response_create_bytes_budget_exceeded` and retry guidance before connect
- **AND** account health is unchanged

#### Scenario: Paused bridge stream
- **WHEN** queued events and deferred reasoning reach 4096 items or 32 MiB for one request, or 256 MiB of retained strings across the process
- **THEN** further payloads exceeding capacity cause one `stream_incomplete` terminal followed by end of stream
- **AND** the reader never waits on the stalled queue, later success cannot replace failure, and detach releases the retained capacity
