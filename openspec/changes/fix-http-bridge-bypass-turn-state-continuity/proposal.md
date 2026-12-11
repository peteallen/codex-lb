# Fix HTTP bridge bypass turn-state leak and stale session-header conflicts

## Summary

Stop HTTP Responses endpoints from minting and returning synthetic `x-codex-turn-state` (`http_turn_*`) headers when the request bypasses the HTTP session bridge, and stop stale or incompatible-model `session_header` durable bridge rows from overriding an explicit unanchored `x-codex-turn-state` owner with `503 continuity_owner_conflict`.

## Why

In production (`2026-12-11`), a `gpt-6.3-astra` Codex session hit a permanent `503 Service Unavailable: Account-owned continuity sources conflict; retry the logical turn` loop right after context compaction:

1. Earlier in the same Codex session, a `gpt-5.6-luna` sub-task entered the HTTP bridge and persisted a `session_header` durable bridge row on Account A (`openai2`), which later closed.
2. When the main `gpt-6.3-astra` turn ran with an `input_image` in context, `stream_http_responses` bypassed the HTTP bridge into `_stream_with_retry`, but `api.py` had already minted and emitted `x-codex-turn-state: http_turn_*` in the HTTP response headers without recording that token in `sticky_sessions` or `http_bridge_sessions`.
3. On the next tool step, Codex echoed that unbound `http_turn_*` header. Because turn-state affinity outranks `session_id` and no mapping existed yet, load balancing selected Account B (`openai1`) and wrote a hard `codex_session` sticky row for `http_turn_*` on Account B (also breaking prompt cache locality).
4. Context compaction then stripped the `input_image`, causing the next `gpt-6.3-astra` step to enter `_stream_via_http_bridge` for the first time with both `x-codex-turn-state` (hard-pinned in `sticky_sessions` to Account B) and `session_id` (matching the closed `gpt-5.6-luna` `session_header` durable row on Account A).
5. `_stream_via_http_bridge` logged `model_transition_isolated`, enforced Account A as `required_account_id`, and collided with Account B in `sticky_selection.py`, failing closed with `503 continuity_owner_conflict` on every retry.

The same conflict also affects legitimate WebSocket-to-HTTP fallback after bare-session cap spillover when a turn-specific `x-codex-turn-state` is hard-bound on Account B while a closed `session_header` durable row exists on Account A.

## Scope

- Share one HTTP bridge bypass predicate between `api.py` (`_stream_responses` and `_collect_responses`) and `stream_http_responses` so bypassed requests (`input_image`, `image_generation`, oversized payloads, and inline compaction triggers) do not mint or return synthetic `x-codex-turn-state` headers.
- Track which alias kinds matched in `DurableBridgeSessionCoordinator.lookup_request_targets`.
- In `_stream_via_http_bridge`, do not enforce a `session_header`-only durable row's owner against an explicit unanchored `x-codex-turn-state` when the durable row has an incompatible model or conflicts with an existing hard `sticky_sessions` owner for that `x-codex-turn-state`, and keep the resulting bridge keyed by `turn_state_header` instead of collapsing onto `session_header`.
- In `lookup_request_targets`, allow an owned `turn_state_header` durable row to supersede a conflicting `session_header` alias only when all turn-specific aliases agree on that single row and the conflicting `session_header` row is closed or has an explicitly incompatible model.
- Add unit and route-level integration regression tests.

## Non-goals

- No new settings, env vars, DB migrations, or dashboard changes.
- No weakening of fail-closed ownership checks for `previous_response_id`, `conversation`, `input_file`, active same-model `session_header` conflicts, or conflicting turn-state vs. previous-response aliases.
