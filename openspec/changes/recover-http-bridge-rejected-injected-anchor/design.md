## Context

The HTTP bridge multiplexes HTTP requests over upstream Responses websockets. For Codex sessions it records the last completed response and, on later full-resend requests, injects that response id as `previous_response_id` and trims the already-stored input prefix. Upstream continuation state is not guaranteed to survive a new websocket or an upstream-side eviction; when it does not, upstream returns `previous_response_not_found`.

## Decisions

- **Replay unanchored, same account.** `untrimmed_effective_payload` already holds the client's payload without the injected anchor (the context-overflow fresh-turn path uses it the same way). The recovery branch for local previous-response errors uses it when the failed request's anchor was proxy-injected over a full-resend payload (`proxy_injected_previous_response_id` and `proxy_injected_anchor_had_full_resend_payload`). The retry keeps the preferred account, so account ownership and pinning are unchanged.
- **Reuse the existing boundary.** The eventless-anchor clear already restricts itself to anchors codex-lb injected onto full-resend-shaped payloads because a delta-only request has no other way to carry its context. This change applies the same boundary to `previous_response_not_found`.
- **Reuse quarantine rather than add state.** Quarantine already makes the next full-resend request take the fresh-session, unanchored path and makes the key's existing sessions non-reusable. It is session-key scoped, TTL-bounded, and cleared by the next completed response. The durable anchor is cleared in the same step, using the existing fenced clear, so a different attach path cannot re-inject it.
- **Record the quarantine where the error is seen.** The reader handler sees the upstream error while the session still owns the durable row, which the fenced clear needs. The recovery branch only decides how to retry.
- **Replay only when the error is attributable to one request.** The existing local recovery path already requires that (a single pending request and an anonymous error). When several requests are pending the error may belong to any of them, so the request fails as before; the quarantine and anchor clear still happen, so the client's retry goes unanchored.
- **Grouped rejections are unchanged.** When one anonymous rejection matches several pending requests the existing grouped failure path runs without the new clear/quarantine. That shape is rare and is not covered by a regression test here.

## Risks / Trade-offs

- While quarantined (at most 10 minutes, or until the next completed response) full-resend requests on that key carry their full input. This is what the client sent, so correctness is unchanged and only request size differs.
- The replay does not require the `fresh_upstream_request_is_retry_safe` proof that gates other fresh replays. That proof protects requests that rely on a proxy-added anchor for context. Here the payload is a full resend, so the replay is exactly the request the client sent, minus context the proxy had added. If such a request relied on the anchor for a tool call, upstream rejects the replay with a tool-call error instead of silently altering the turn.
- A request-scoped replay of a full resend repeats upstream work if the first attempt had already started producing output. The error arrives before `response.created`, and the replay is only attempted when nothing has been yielded downstream.
