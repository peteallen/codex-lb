# Context: HTTP Bridge Bypass Turn-State Continuity

## Purpose & Scope

Prevent `codex-lb` from splitting a Codex HTTP turn across accounts when an image-capable, oversized, or inline-compaction request bypasses the HTTP bridge, and prevent stale/unrelated `session_header` durable bridge rows from triggering `503 continuity_owner_conflict` when an explicit `x-codex-turn-state` later enters the bridge.

See normative requirements in [spec.md](specs/responses-api-compat/spec.md) and the main capability spec [openspec/specs/responses-api-compat/spec.md](../../specs/responses-api-compat/spec.md).

## Decision Rationale & Alternatives Considered

- **Alternative 1 (bind synthetic `http_turn_*` inside `_stream_with_retry` on bypass):** Rejected because raw HTTP streaming does not own an HTTP bridge session or durable alias; minting a bridge-prefixed `http_turn_*` token on a non-bridged path blurs bridge vs. non-bridge provenance and still creates a token that never exists in `http_bridge_session_aliases`. Omitting the synthetic bridge header on bypass matches the existing behavior when `http_responses_session_bridge_enabled=False`.
- **Alternative 2 (stop passing `session_header` to `lookup_request_targets` whenever `turn_state` is present):** Rejected because existing contracts intentionally detect conflicting active durable aliases (`turn_state` vs `session_header`) and allow an unowned fresh `http_turn_*` to fall back to a warm compatible `session_header` session. Narrowing the override to `session_header`-only misses against incompatible-model or conflicting hard `sticky_sessions` turn-state owners preserves both invariants.

## Constraints

- MUST NOT weaken fail-closed checks for `previous_response_id`, `conversation`, `input_file` pins, or active same-model alias divergence.
- MUST NOT add new settings, migrations, or redundant state tables.

## Failure Modes & Edge Cases

- **Bypassed first turn followed by text-only post-compaction turn:** Without Fix 1, Step 1 emits an unbound `http_turn_*`, Step 2 jumps accounts and loses prompt cache hits, and compaction removing the image activates the bridge and hits a permanent 503 loop. With Fix 1, Step 1 emits no synthetic `http_turn_*`, all bypassed steps remain on the `session_id` account, and post-compaction bridge entry stays on that same account.
- **Pre-existing leaked `http_turn_*` or WebSocket→HTTP fallback after bare-session cap spillover:** An account-B `sticky_sessions` row for `x-codex-turn-state` meets a closed or cross-model account-A `session_header` durable row. Fix 2 isolates the unanchored `turn_state_header` lane on account B on both the first bridged request and subsequent follow-up requests.
- **Conflicting `previous_response_id` or active same-model `session_header`:** Continues to fail closed with `continuity_owner_conflict`.

## Concrete Example

1. `19:33:55Z`: `gpt-5.6-luna` on `session_id=S` creates durable bridge row `session_header=hash(S\0S)` on Account A, later closed at `19:49:16Z`.
2. `19:49:50Z`: `gpt-6.3-astra` with `input_image=True` and `session_id=S` bypasses the HTTP bridge on Account A. With Fix 1, no synthetic `x-codex-turn-state: http_turn_*` header is returned, so `19:49:57Z`..`19:53:01Z` remain on Account A with full prompt-cache hits.
3. Even if a client already holds `x-codex-turn-state: http_turn_X` bound in `sticky_sessions` to Account B and sends post-compaction `gpt-6.3-astra` (`previous_response_id=None`) with `session_id=S`, Fix 2 ignores the closed `gpt-5.6-luna` `session_header` row, creates a `turn_state_header` bridge session on Account B, and resolves subsequent turns with both headers to that `turn_state_header` row on Account B.
