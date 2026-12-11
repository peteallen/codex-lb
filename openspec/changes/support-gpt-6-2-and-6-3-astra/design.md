## Context

Live upstream model discovery already surfaces `gpt-6.3-astra`, `gpt-6.2-astra`, `gpt-6.2-sol`, and `gpt-6.1-terra`. The remaining gaps are local API-equivalent pricing, file-id extraction for GPT-6.3 Astra's native audio/video inputs, and full-stack support for its `persistent` reasoning effort.

## Goals / Non-Goals

**Goals:** Accurate API-equivalent cost accounting and historical backfill support for GPT-6.1 Terra, GPT-6.2, and GPT-6.3 Astra; safe file-pinned routing for audio/video `file_id` references; end-to-end `persistent` reasoning effort support aligned with `openai/codex`.

**Non-Goals:** Changing default models, adding new `CODEX_LB_*` settings, altering `/v1/chat/completions` `input_audio` rejection contract, adding database schema migrations, or retroactively repricing pre-November-21 `gpt-5.6-sol` history.

## Decisions

1. **Pricing snapshot (`2026-12-11`):** Verified directly against `https://developers.openai.com/api/docs/pricing.md` and per-model pages (`gpt-6.3-astra`, `gpt-6.2-astra`, `gpt-6.2-sol`, `gpt-6.1-terra`).
   - `gpt-6.3-astra`: Standard `$8 / $0.40 / $40` (<=272K) and `$16 / $0.80 / $60` (>272K), Fast 2x, 1.25x 30m cache writes; no Flex or Ultrafast.
   - `gpt-6.2-astra`: Same Standard/Fast/long-context/cache-write rates plus Ultrafast 3x (`$24 / $1.20 / $120` short, `$48 / $2.40 / $180` long, promotional through Feb 28, 2027); no Flex.
   - `gpt-6.2-sol`: Standard `$2 / $0.10 / $10` short, `$4 / $0.20 / $15` long, Fast 2x, Ultrafast 3x (`$6 / $0.30 / $30` short, `$12 / $0.60 / $45` long, through Feb 28, 2027), 1.25x cache writes; no Flex.
   - `gpt-6.1-terra`: Standard `$1 / $0.05 / $5` short, `$2 / $0.10 / $7.50` long, Fast 2x, Flex 0.5x, 1.25x cache writes; no Ultrafast.
   - `gpt-6.1-sol`: Add published Ultrafast rates (`$12 / $0.60 / $60` short, `$24 / $1.20 / $90` long).
   - `gpt-5.6-sol`: Update to post-promotional rates (`$5 / $0.50 / $30` short, `$10 / $1 / $45` long, Fast 2x, Flex 0.5x).
   - Keep explicit `-20*` and `-snapshot` aliases only; never add broad family wildcards.
2. **Audio/video file-id pinning:** Extend `_is_input_file_with_id` / `extract_input_file_ids` in `app/core/openai/requests.py` to match `type in {"input_file", "input_audio", "input_video_reference"}` when a non-empty string `file_id` is present, so all existing file-owner pinning, retry, affinity, and bridge-forwarding checks apply uniformly without duplicating logic.
3. **`persistent` reasoning effort:** Mirror `openai/codex` (`codex-rs/protocol/src/openai_models/reasoning_effort.rs`): keep `"persistent"` in catalog/dashboard/API-key/automation config, and alias `"persistent"` -> `"disabled"` when building outbound upstream Responses/Chat payloads. For `"ultra"`, honor the catalog model's `multi_agent_reasoning_effort` when present and valid (e.g. `"xhigh"` on `gpt-6.3-astra`), falling back to `"max"`.

## Risks / Trade-offs

- Updating `gpt-5.6-sol` to its post-promotional published price affects new `gpt-5.6-sol` traffic; operators must avoid passing `--model gpt-5.6-sol` over pre-Nov-21 history during cost repair.
- GPT-6.2 Ultrafast promotional 3x pricing is scheduled to rise to 6x on March 1, 2027 (Pacific time); this is documented in `current-pricing.md` for future snapshot refreshes.

## Migration Plan

No Alembic migration. After restarting `codex-lb` with the updated code and backing up `.codex-lb/store.db`, preview and apply `scripts/repair_cost_estimates.py` for `--model gpt-6.2-astra --model gpt-6.2-sol --model gpt-6.1-terra`.
