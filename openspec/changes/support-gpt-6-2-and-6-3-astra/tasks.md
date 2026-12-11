## 1. Pricing and documentation

- [x] 1.1 Add `gpt-6.3-astra`, `gpt-6.2-astra`, `gpt-6.2-sol`, and `gpt-6.1-terra` rates and snapshot aliases to `app/core/usage/pricing.py`, add `gpt-6.1-sol` Ultrafast rates, and update `gpt-5.6-sol` to post-promotional rates.
- [x] 1.2 Update `openspec/specs/api-keys/current-pricing.md` and `openspec/specs/api-keys/spec.md` with the December 11, 2026 verified pricing snapshot.

## 2. GPT-6.3 Astra request and reasoning compatibility

- [x] 2.1 Extend `extract_input_file_ids` in `app/core/openai/requests.py` to recognize `input_audio` and `input_video_reference` `file_id` references for file-pinned account routing.
- [x] 2.2 Support `persistent` reasoning effort across `/api/models`, API keys, automations, thinking alias normalization, and proxy wire aliasing (`persistent` -> `disabled`, model-aware `ultra`).
- [x] 2.3 Update frontend schemas, dialogs, mocks, and locales (`en`, `ko`, `zh-CN`) for `persistent` reasoning effort and rebuild `app/static/`.

## 3. Verification and backfill

- [x] 3.1 Add unit and integration tests for new pricing, cost repair, audio/video `file_id` extraction, and `persistent` reasoning effort (backend + frontend).
- [x] 3.2 Run pytest, ruff, ty, frontend lint/typecheck/tests/build, and spec checks.
- [x] 3.3 Restart `codex-lb`, back up `.codex-lb/store.db`, preview and apply historical cost repair for `gpt-6.2-astra`, `gpt-6.2-sol`, and `gpt-6.1-terra`, and verify updated reporting totals.
