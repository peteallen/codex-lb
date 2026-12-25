## Context

The Codex HTTP endpoint rejects anchored requests. After a large HTTP resend, even a small client delta can reference that HTTP response.

## Goals / Non-Goals

Keep complete turns, account ownership, cancellation cleanup and the existing reporting customization. Avoid storing conversation bodies for recovery.

## Decisions

Resolve ownership first. Use only a verified complete request on HTTP. Otherwise signal previous_response_not_found to native Codex so it can resend its own transcript. Preserve file and key constraints. Cap queue buffering and fail a stalled stream explicitly. Port the cancellation measure onto the fork migration head.

## Risks / Trade-offs

An unknown anchor costs a client retry. Historical folded counters retain their previous interpretation. Test offline, including a database downgrade, and require a coordinated maintenance window with an independent fallback.
