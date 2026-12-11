## ADDED Requirements

### Requirement: December 2026 GPT-6.1 Terra, GPT-6.2, and GPT-6.3 Astra models have complete API cost estimates

The pricing registry MUST recognize `gpt-6.3-astra`, `gpt-6.2-astra`, `gpt-6.2-sol`, and `gpt-6.1-terra` and their dated (`-20*`) and `-snapshot` aliases, using the official OpenAI API rates verified December 11, 2026 (USD per 1M input / cached-input / output tokens):

- `gpt-6.3-astra`: Standard `8 / 0.40 / 40` through 272,000 input tokens and `16 / 0.80 / 60` above 272,000 input tokens; Fast/priority `16 / 0.80 / 80` short and `32 / 1.60 / 120` long; cache writes `1.25x` effective input rate; no Flex or Ultrafast rates.
- `gpt-6.2-astra`: Standard `8 / 0.40 / 40` short and `16 / 0.80 / 60` long; Fast/priority `16 / 0.80 / 80` short and `32 / 1.60 / 120` long; Ultrafast `24 / 1.20 / 120` short and `48 / 2.40 / 180` long (3x promotional rate through February 28, 2027); cache writes `1.25x` effective input rate; no Flex rates.
- `gpt-6.2-sol`: Standard `2 / 0.10 / 10` short and `4 / 0.20 / 15` long; Fast/priority `4 / 0.20 / 20` short and `8 / 0.40 / 30` long; Ultrafast `6 / 0.30 / 30` short and `12 / 0.60 / 45` long (3x promotional rate through February 28, 2027); cache writes `1.25x` effective input rate; no Flex rates.
- `gpt-6.1-terra`: Standard `1 / 0.05 / 5` short and `2 / 0.10 / 7.50` long; Fast/priority `2 / 0.10 / 10` short and `4 / 0.20 / 15` long; Flex `0.50 / 0.025 / 2.50` short and `1 / 0.05 / 3.75` long; cache writes `1.25x` effective input rate; no Ultrafast rates.

`gpt-6.1-sol` MUST additionally price Ultrafast at `12 / 0.60 / 60` short and `24 / 1.20 / 90` long. Reservation, settlement, request-log, and cost-repair paths MUST use the same rates.

#### Scenario: GPT-6.2 Astra prices Standard, Fast, Ultrafast, cache writes, and long context

- **WHEN** `gpt-6.2-astra` usage reports 200,000 input, 100,000 cached input, 40,000 cache-write, and 100,000 output tokens
- **THEN** Standard cost is `$4.92`, Fast/priority cost is `$9.84`, and Ultrafast cost is `$14.76`
- **WHEN** `gpt-6.2-astra` usage reports 300,000 input, 50,000 cached input, 40,000 cache-write, and 100,000 output tokens
- **THEN** Standard cost is `$10.20`, Fast/priority cost is `$20.40`, and Ultrafast cost is `$30.60`

#### Scenario: GPT-6.3 Astra prices Standard and Fast without inventing Ultrafast or Flex discounts

- **WHEN** `gpt-6.3-astra` usage reports 200,000 input, 100,000 cached input, 40,000 cache-write, and 100,000 output tokens
- **THEN** Standard cost is `$4.92` and Fast/priority cost is `$9.84`
- **AND** unsupported `flex` or `ultrafast` tiers fall back to Standard rates rather than applying another model's multiplier

#### Scenario: GPT-6.2 Sol and GPT-6.1 Terra resolve exact models and dated snapshots

- **WHEN** pricing resolves `gpt-6.2-sol-2026-11-17` and `gpt-6.1-terra-2026-10-26`
- **THEN** they resolve to `gpt-6.2-sol` and `gpt-6.1-terra` respectively

## MODIFIED Requirements

### Requirement: GPT-5.6 usage cost pricing matches the current published rates

When computing API-key usage, request-log, reservation, or aggregate cost for the canonical GPT-5.6 models, the system MUST use these USD-per-1M-token rates for input, cached input, and output, as published by the official OpenAI API pricing table on December 11, 2026:

| Model | Standard short | Fast/priority short | Flex short | Standard long | Fast/priority long | Flex long |
| --- | --- | --- | --- | --- | --- | --- |
| `gpt-5.6-sol` | `5 / 0.50 / 30` | `10 / 1.00 / 60` | `2.50 / 0.25 / 15` | `10 / 1.00 / 45` | `20 / 2.00 / 90` | `5 / 0.50 / 22.50` |
| `gpt-5.6-terra` | `2 / 0.20 / 12` | `4 / 0.40 / 24` | `1 / 0.10 / 6` | `4 / 0.40 / 18` | `8 / 0.80 / 36` | `2 / 0.20 / 9` |
| `gpt-5.6-luna` | `0.20 / 0.02 / 1.20` | `0.40 / 0.04 / 2.40` | `0.10 / 0.01 / 0.60` | `0.40 / 0.04 / 1.80` | `0.80 / 0.08 / 3.60` | `0.20 / 0.02 / 0.90` |

#### Scenario: GPT-5.6 Sol uses post-promotional published rates

- **WHEN** a short-context Standard request for `gpt-5.6-sol` has 200,000 input, 100,000 cached input, and 1,000,000 output tokens
- **THEN** the token cost is `$30.55`

### Requirement: API keys can enforce extended reasoning efforts

The dashboard API key CRUD surface MUST allow callers to persist optional enforced reasoning efforts advertised by the model catalog, including extended efforts `max`, `ultra`, and `persistent`.

#### Scenario: API key accepts persistent enforced reasoning effort on create and update

- **WHEN** a dashboard client creates or updates an API key with `enforcedReasoningEffort: "persistent"`
- **THEN** the request is accepted
- **AND** the response returns `enforcedReasoningEffort: "persistent"`
