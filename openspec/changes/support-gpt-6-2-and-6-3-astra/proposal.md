## Why

OpenAI released GPT-6.1 Terra (October 2026), the GPT-6.2 family (`gpt-6.2-astra`, `gpt-6.2-sol`, November 2026), and GPT-6.3 Astra (`gpt-6.3-astra`, December 11, 2026). The live upstream Codex catalog already discovers these models, but:

- `gpt-6.3-astra`, `gpt-6.2-astra`, `gpt-6.2-sol`, and `gpt-6.1-terra` have no pricing entries in `DEFAULT_PRICING_MODELS`, causing new requests, API-key cost quotas, and historical reports to record `NULL` / `$0.00` cost.
- `gpt-6.1-sol` is missing its published Ultrafast tier rates, and `gpt-5.6-sol`'s promotional rate expired after November 21, 2026.
- GPT-6.3 Astra introduces native audio/video file references (`input_audio`, `input_video_reference` with `file_id`) and the `persistent` reasoning effort, which currently bypass file-pinned account routing and are stripped/rejected by dashboard, API-key, automation, and wire-alias paths.

## What Changes

- Add published December 11, 2026 API pricing and snapshot aliases for `gpt-6.3-astra`, `gpt-6.2-astra`, `gpt-6.2-sol`, and `gpt-6.1-terra`, add `gpt-6.1-sol` Ultrafast rates, and update `gpt-5.6-sol` to its post-promotional published rates.
- Update `openspec/specs/api-keys/current-pricing.md` with the December 11, 2026 verified sources, tier rules, and historical cost-repair instructions for the missing models.
- Extract `file_id` references from `input_audio` and `input_video_reference` items alongside `input_file` and `input_image` so multi-account routing keeps file-backed audio/video requests pinned to the uploading account.
- Expose and support the `persistent` reasoning effort across `/api/models`, API-key CRUD, automations, frontend schemas/dialogs/locales, and proxy wire aliasing (`persistent` -> `disabled`, plus respecting catalog `multi_agent_reasoning_effort` for `ultra`).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `api-keys`: December 2026 GPT-6.1 Terra, GPT-6.2, and GPT-6.3 Astra pricing, GPT-6.1 Sol Ultrafast rates, post-promotional GPT-5.6 Sol rates, and `persistent` enforced reasoning effort support.
- `model-catalog-compat`: Expose `persistent` in `/api/models` `supportedReasoningEfforts`.
- `responses-api-compat`: File-pinned account routing for `input_audio` and `input_video_reference` `file_id` references, plus wire-safe aliasing of `persistent` -> `disabled` and model-specific `ultra` resolution.
- `frontend-architecture`: Support `persistent` reasoning effort in dashboard API-key and automation schemas, pickers, and locales.

## Impact

Updates pricing tables, request file-id extraction, reasoning-effort normalization/CRUD schemas, frontend schemas/dialogs/locales, and OpenSpec docs/tests. No database schema migration or new environment setting is required; historical backfill is run explicitly via `scripts/repair_cost_estimates.py`.
