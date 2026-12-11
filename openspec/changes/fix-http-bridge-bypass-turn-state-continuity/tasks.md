## 1. Bypass Turn-State Emission

- [x] 1.1 Extract a shared HTTP bridge bypass predicate (`_evaluate_http_bridge_bypass` / `_http_bridge_payload_bypasses_bridge`) and reuse it in `stream_http_responses` and `api.py`.
- [x] 1.2 Ensure `_stream_responses` (including inline compaction triggers) and `_collect_responses` do not synthesize or emit `x-codex-turn-state` when the HTTP bridge is bypassed.

## 2. Turn-State vs Stale/Cross-Model Session-Header Isolation

- [x] 2.1 Move `http_bridge_models_compatible` to `app/modules/proxy/continuity.py` and record `matched_alias_kinds` on `DurableBridgeLookup` in `lookup_request_targets`.
- [x] 2.2 In `_stream_via_http_bridge` and `_get_or_create_http_bridge_session`, isolate unanchored explicit `x-codex-turn-state` requests from `session_header`-only durable rows that have an incompatible model or conflict with an existing hard `sticky_sessions` owner for that turn-state, keeping the session keyed by `turn_state_header`.
- [x] 2.3 In `lookup_request_targets`, allow a single owned `turn_state_header` durable row to supersede a conflicting `session_header` alias only when every conflicting `session_header` row is closed or has an explicitly incompatible model.

## 3. Regression Coverage & Verification

- [x] 3.1 Add unit tests in `tests/unit/test_durable_bridge_sessions.py` and `tests/unit/test_proxy_http_bridge.py`.
- [x] 3.2 Add route-level integration tests in `tests/integration/test_http_responses_bridge.py` covering image/oversized/compact bypass turn-state omission, post-compaction cross-model recovery (Request 1 + Request 2), same-model WS-to-HTTP fallback, and fail-closed conflict guards.
- [x] 3.3 Sync requirements and context into `openspec/specs/responses-api-compat/` and run focused pytest suites, ruff, and strict OpenSpec validation.
