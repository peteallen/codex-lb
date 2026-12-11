# Recover HTTP bridge requests whose injected anchor upstream rejects

## Summary

When codex-lb itself injects a `previous_response_id` into an HTTP bridge request that already carries the client's full history, and upstream answers `previous_response_not_found`, replay the client's own unanchored request once instead of re-sending the rejected anchor. Stop later requests on the same conversation from re-injecting that anchor or re-attaching to the connection that rejected it.

## Why

Production incident (2026-11-06, `gpt-6-astra`, one Codex session): a conversation that had been succeeding began failing with `stream_incomplete` for about a minute. Request logs and the service log showed:

- the client sent a full resend (157 input items, no `previous_response_id`);
- codex-lb trimmed it to 5 items and injected `previous_response_id=resp_…` (session-level and durable-reattach injection);
- on a newly created upstream websocket, upstream answered `previous_response_not_found`;
- the "recover locally" path re-attached and re-sent the **same** dead anchor, which failed again;
- the next client retry **re-used** the bridge session that had just received the error; upstream had dropped that socket, producing `no close frame received or sent`;
- two such failures opened the retry circuit for 60 seconds, so further retries failed fast until an unrelated long request completed and reset it.

The client never lost any context: the full history was in its request. The failure came entirely from the proxy's optimization (anchor injection plus input trimming) and from having no fallback when upstream no longer honors the anchor.

## What Changes

- On upstream `previous_response_not_found` for a request whose anchor codex-lb injected over a full-resend payload, the HTTP bridge MUST replay the client's original payload without `previous_response_id`, once, on the same account.
- The same event MUST clear the durable response anchor and quarantine the session key (existing #1534 mechanism), so later full-resend requests on that key are sent unanchored on a fresh session instead of re-attaching to the rejecting connection. A completed response clears the quarantine as it does today.
- Client-supplied anchors and delta-only payloads keep their current recover-or-fail-closed behavior.

## Capabilities

### Modified Capabilities
- `responses-api-compat`: adds an HTTP bridge requirement for rejected proxy-injected anchors.

## Non-Goals

- No change to when anchors are injected or to the trim logic.
- No change to retry-circuit thresholds, account selection, or account-health writes.
- No new settings, migrations, dashboard fields, or documentation pages.
- No change to WebSocket-route behavior, which already replays safe full resends.
