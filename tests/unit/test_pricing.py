from __future__ import annotations

import pytest

from app.core.openai.models import ResponseUsage, ResponseUsageDetails
from app.core.usage.pricing import (
    DEFAULT_MODEL_ALIASES,
    DEFAULT_PRICING_MODELS,
    CostItem,
    ModelPrice,
    UsageTokens,
    calculate_cost_breakdown_from_usage,
    calculate_cost_from_usage,
    calculate_costs,
    get_pricing_for_model,
    resolve_model_alias,
)

pytestmark = pytest.mark.unit


def test_resolve_model_alias_longest_match():
    aliases = {
        "gpt-5*": "gpt-5",
        "gpt-5.1-codex*": "gpt-5.1-codex",
        "gpt-5.1-codex-max*": "gpt-5.1-codex-max",
    }
    assert resolve_model_alias("gpt-5.1-codex-max-2025", aliases) == "gpt-5.1-codex-max"


def test_get_pricing_for_model_alias():
    result = get_pricing_for_model("gpt-5.1-codex-mini-2025", DEFAULT_PRICING_MODELS, DEFAULT_MODEL_ALIASES)
    assert result is not None
    model, price = result
    assert model == "gpt-5.1-codex-mini"
    assert price.output_per_1m == 2.0


def test_get_pricing_for_model_gpt_5_3_alias():
    result = get_pricing_for_model("gpt-5.3-codex-2026", DEFAULT_PRICING_MODELS, DEFAULT_MODEL_ALIASES)
    assert result is not None
    model, _ = result
    assert model == "gpt-5.3-codex"


def test_get_pricing_for_model_gpt_5_3_codex_spark_is_unpublished():
    result = get_pricing_for_model("gpt-5.3-codex-spark", DEFAULT_PRICING_MODELS, DEFAULT_MODEL_ALIASES)

    assert result is None


def test_get_pricing_for_model_gpt_5_3_chat_alias():
    result = get_pricing_for_model("gpt-5.3-chat-latest", DEFAULT_PRICING_MODELS, DEFAULT_MODEL_ALIASES)
    assert result is not None
    model, _ = result
    assert model == "gpt-5.3-chat-latest"


def test_get_pricing_for_model_gpt_5_3_plain_alias():
    result = get_pricing_for_model("gpt-5.3-2026-01-01", DEFAULT_PRICING_MODELS, DEFAULT_MODEL_ALIASES)
    assert result is not None
    model, _ = result
    assert model == "gpt-5.3"


def test_get_pricing_for_model_gpt_5_4_alias():
    result = get_pricing_for_model("gpt-5.4-2026", DEFAULT_PRICING_MODELS, DEFAULT_MODEL_ALIASES)
    assert result is not None
    model, _ = result
    assert model == "gpt-5.4"


@pytest.mark.parametrize(
    ("requested_model", "canonical_model"),
    [
        ("gpt-5.6", "gpt-5.6-sol"),
        ("gpt-5.6-2026-07-13", "gpt-5.6-sol"),
        ("gpt-5.6-sol", "gpt-5.6-sol"),
        ("gpt-5.6-sol-2026-07-13", "gpt-5.6-sol"),
        ("gpt-5.6-terra", "gpt-5.6-terra"),
        ("gpt-5.6-terra-2026-07-13", "gpt-5.6-terra"),
        ("gpt-5.6-luna", "gpt-5.6-luna"),
        ("gpt-5.6-luna-2026-07-13", "gpt-5.6-luna"),
    ],
)
def test_get_pricing_for_model_gpt_5_6_aliases(requested_model: str, canonical_model: str) -> None:
    result = get_pricing_for_model(requested_model, DEFAULT_PRICING_MODELS, DEFAULT_MODEL_ALIASES)

    assert result == (canonical_model, DEFAULT_PRICING_MODELS[canonical_model])


@pytest.mark.parametrize(
    ("requested_model", "canonical_model"),
    [
        ("gpt-6.3-astra", "gpt-6.3-astra"),
        ("gpt-6.3-astra-2026-12-11", "gpt-6.3-astra"),
        ("gpt-6.3-astra-snapshot", "gpt-6.3-astra"),
        ("gpt-6.2-astra", "gpt-6.2-astra"),
        ("gpt-6.2-astra-2026-11-17", "gpt-6.2-astra"),
        ("gpt-6.2-astra-snapshot", "gpt-6.2-astra"),
        ("gpt-6.2-sol", "gpt-6.2-sol"),
        ("gpt-6.2-sol-2026-11-17", "gpt-6.2-sol"),
        ("gpt-6.2-sol-snapshot", "gpt-6.2-sol"),
        ("gpt-6.1-terra", "gpt-6.1-terra"),
        ("gpt-6.1-terra-2026-10-26", "gpt-6.1-terra"),
        ("gpt-6.1-terra-snapshot", "gpt-6.1-terra"),
        ("gpt-6-astra-snapshot", "gpt-6-astra"),
        ("gpt-6.1-sol", "gpt-6.1-sol"),
        ("gpt-6.1-sol-2026-09-29", "gpt-6.1-sol"),
        ("gpt-6.1-sol-snapshot", "gpt-6.1-sol"),
        ("gpt-6-sol", "gpt-6-sol"),
        ("gpt-6-sol-2026-09-29", "gpt-6-sol"),
        ("gpt-6-sol-snapshot", "gpt-6-sol"),
        ("gpt-6-luna", "gpt-6-luna"),
        ("gpt-6-luna-2026-09-29", "gpt-6-luna"),
        ("gpt-6-luna-snapshot", "gpt-6-luna"),
    ],
)
def test_get_pricing_for_model_gpt_6_aliases(requested_model: str, canonical_model: str) -> None:
    result = get_pricing_for_model(requested_model, DEFAULT_PRICING_MODELS, DEFAULT_MODEL_ALIASES)

    assert result == (canonical_model, DEFAULT_PRICING_MODELS[canonical_model])


def test_get_pricing_for_model_gpt_5_4_mini_alias():
    result = get_pricing_for_model("gpt-5.4-mini-2026-03-17", DEFAULT_PRICING_MODELS, DEFAULT_MODEL_ALIASES)
    assert result is not None
    model, price = result
    assert model == "gpt-5.4-mini"
    assert price.input_per_1m == 0.75
    assert price.cached_input_per_1m == 0.075
    assert price.output_per_1m == 4.5


def test_get_pricing_for_model_gpt_5_4_nano_alias():
    result = get_pricing_for_model("gpt-5.4-nano-2026-03-17", DEFAULT_PRICING_MODELS, DEFAULT_MODEL_ALIASES)
    assert result is not None
    model, price = result
    assert model == "gpt-5.4-nano"
    assert price.input_per_1m == 0.20
    assert price.cached_input_per_1m == 0.02
    assert price.output_per_1m == 1.25


def test_get_pricing_for_model_gpt_5_2_codex_alias():
    result = get_pricing_for_model("gpt-5.2-codex-2026-03-17", DEFAULT_PRICING_MODELS, DEFAULT_MODEL_ALIASES)
    assert result is not None
    model, _ = result
    assert model == "gpt-5.2-codex"


def test_get_pricing_for_model_gpt_5_2_chat_latest_alias():
    result = get_pricing_for_model("gpt-5.2-chat-latest", DEFAULT_PRICING_MODELS, DEFAULT_MODEL_ALIASES)
    assert result is not None
    model, _ = result
    assert model == "gpt-5.2-chat-latest"


@pytest.mark.parametrize(
    "model",
    [
        "gpt-5.4-cyber",
        "gpt-6-astra-pro",
        "gpt-6-astra-future",
        "gpt-6.3-astra-pro",
        "gpt-6.2-luna",
        "gpt-5.3-codex-spark-2026-09-04",
    ],
)
def test_get_pricing_for_model_does_not_guess_distinct_model_prices(model: str) -> None:
    assert get_pricing_for_model(model, DEFAULT_PRICING_MODELS, DEFAULT_MODEL_ALIASES) is None


def test_calculate_cost_from_usage_cached_tokens():
    usage = ResponseUsage(
        input_tokens=1000,
        output_tokens=500,
        input_tokens_details=ResponseUsageDetails(cached_tokens=200),
    )
    price = ModelPrice(input_per_1m=2.0, cached_input_per_1m=0.5, output_per_1m=4.0)
    cost = calculate_cost_from_usage(usage, price)
    expected = (800 / 1_000_000) * 2.0 + (200 / 1_000_000) * 0.5 + (500 / 1_000_000) * 4.0
    assert cost == pytest.approx(expected)


def test_calculate_cost_breakdown_from_usage_cached_tokens():
    usage = UsageTokens(
        input_tokens=1_000.0,
        output_tokens=500.0,
        cached_input_tokens=200.0,
    )
    price = ModelPrice(input_per_1m=2.0, cached_input_per_1m=0.5, output_per_1m=4.0)

    breakdown = calculate_cost_breakdown_from_usage(usage, price)

    assert breakdown is not None
    assert breakdown.input_usd == pytest.approx((800 / 1_000_000) * 2.0)
    assert breakdown.cached_input_usd == pytest.approx((200 / 1_000_000) * 0.5)
    assert breakdown.output_usd == pytest.approx((500 / 1_000_000) * 4.0)
    assert breakdown.total_usd == pytest.approx(
        ((800 / 1_000_000) * 2.0) + ((200 / 1_000_000) * 0.5) + ((500 / 1_000_000) * 4.0)
    )


def test_calculate_cost_breakdown_from_usage_clamps_cached_tokens():
    usage = UsageTokens(
        input_tokens=100.0,
        output_tokens=500.0,
        cached_input_tokens=200.0,
    )
    price = ModelPrice(input_per_1m=2.0, cached_input_per_1m=0.5, output_per_1m=4.0)

    breakdown = calculate_cost_breakdown_from_usage(usage, price)

    assert breakdown is not None
    assert breakdown.input_usd == pytest.approx(0.0)
    assert breakdown.cached_input_usd == pytest.approx((100 / 1_000_000) * 0.5)
    assert breakdown.output_usd == pytest.approx((500 / 1_000_000) * 4.0)
    assert breakdown.total_usd == pytest.approx(((100 / 1_000_000) * 0.5) + ((500 / 1_000_000) * 4.0))


def test_calculate_cost_breakdown_from_usage_priority_service_tier():
    usage = UsageTokens(
        input_tokens=1_000_000.0,
        output_tokens=1_000_000.0,
        cached_input_tokens=100_000.0,
    )
    price = ModelPrice(
        input_per_1m=2.5,
        cached_input_per_1m=0.25,
        output_per_1m=15.0,
        priority_input_per_1m=5.0,
        priority_cached_input_per_1m=0.5,
        priority_output_per_1m=30.0,
    )

    breakdown = calculate_cost_breakdown_from_usage(
        usage,
        price,
        service_tier="priority",
    )

    assert breakdown is not None
    assert breakdown.input_usd == pytest.approx(4.5)
    assert breakdown.cached_input_usd == pytest.approx(0.05)
    assert breakdown.output_usd == pytest.approx(30.0)
    assert breakdown.total_usd == pytest.approx(34.55)


def test_calculate_cost_breakdown_from_usage_precision_rounds_components_first():
    usage = UsageTokens(
        input_tokens=200_000.0,
        output_tokens=100_000.0,
        cached_input_tokens=100_000.0,
    )
    price = ModelPrice(input_per_1m=0.144, cached_input_per_1m=0.144, output_per_1m=0.144)

    breakdown = calculate_cost_breakdown_from_usage(usage, price, precision=2)

    assert breakdown is not None
    assert breakdown.input_usd == pytest.approx(0.01)
    assert breakdown.cached_input_usd == pytest.approx(0.01)
    assert breakdown.output_usd == pytest.approx(0.01)
    assert breakdown.total_usd == pytest.approx(0.03)


def test_calculate_cost_from_usage_priority_service_tier():
    usage = UsageTokens(input_tokens=1_000_000.0, output_tokens=1_000_000.0)
    price = DEFAULT_PRICING_MODELS["gpt-5.4"]

    cost = calculate_cost_from_usage(usage, price, service_tier="priority")

    assert cost == pytest.approx(35.0)


def test_calculate_cost_from_usage_flex_service_tier():
    usage = UsageTokens(input_tokens=1_000_000.0, output_tokens=1_000_000.0)
    price = DEFAULT_PRICING_MODELS["gpt-5.4-mini"]

    cost = calculate_cost_from_usage(usage, price, service_tier="flex")

    assert cost == pytest.approx(2.625)


@pytest.mark.parametrize("service_tier", ["priority", "fast"])
def test_calculate_cost_from_usage_gpt_5_4_mini_fast_service_tier(service_tier: str) -> None:
    usage = UsageTokens(input_tokens=1_000_000.0, output_tokens=1_000_000.0)
    price = DEFAULT_PRICING_MODELS["gpt-5.4-mini"]

    cost = calculate_cost_from_usage(usage, price, service_tier=service_tier)

    assert cost == pytest.approx(10.5)


@pytest.mark.parametrize(
    ("model", "expected_cost"),
    [
        ("gpt-5.5", 86.375),
        ("gpt-5.4", 34.55),
        ("gpt-5.4-mini", 10.365),
    ],
)
def test_calculate_cost_from_usage_published_fast_rates(model: str, expected_cost: float) -> None:
    usage = UsageTokens(
        input_tokens=1_000_000.0,
        output_tokens=1_000_000.0,
        cached_input_tokens=100_000.0,
    )

    cost = calculate_cost_from_usage(usage, DEFAULT_PRICING_MODELS[model], service_tier="fast")

    assert cost == pytest.approx(expected_cost)


@pytest.mark.parametrize(
    ("model", "service_tier", "expected_cost"),
    [
        ("gpt-5.6-sol", None, 30.55),
        ("gpt-5.6-sol", "flex", 15.275),
        ("gpt-5.6-sol", "priority", 61.1),
        ("gpt-5.6-sol", "fast", 61.1),
        ("gpt-5.6-terra", None, 12.22),
        ("gpt-5.6-terra", "flex", 6.11),
        ("gpt-5.6-terra", "priority", 24.44),
        ("gpt-5.6-terra", "fast", 24.44),
        ("gpt-5.6-luna", None, 1.222),
        ("gpt-5.6-luna", "flex", 0.611),
        ("gpt-5.6-luna", "priority", 2.444),
        ("gpt-5.6-luna", "fast", 2.444),
    ],
)
def test_calculate_cost_from_usage_gpt_5_6_service_tiers(
    model: str,
    service_tier: str | None,
    expected_cost: float,
) -> None:
    usage = UsageTokens(
        input_tokens=200_000.0,
        output_tokens=1_000_000.0,
        cached_input_tokens=100_000.0,
    )

    cost = calculate_cost_from_usage(usage, DEFAULT_PRICING_MODELS[model], service_tier=service_tier)

    assert cost == pytest.approx(expected_cost)


@pytest.mark.parametrize(
    ("model", "service_tier", "expected_cost"),
    [
        ("gpt-5.6-sol", None, 7.05),
        ("gpt-5.6-sol", "flex", 3.525),
        ("gpt-5.6-sol", "priority", 14.1),
        ("gpt-5.6-sol", "fast", 14.1),
        ("gpt-5.6-terra", None, 2.82),
        ("gpt-5.6-terra", "flex", 1.41),
        ("gpt-5.6-terra", "priority", 5.64),
        ("gpt-5.6-terra", "fast", 5.64),
        ("gpt-5.6-luna", None, 0.282),
        ("gpt-5.6-luna", "flex", 0.141),
        ("gpt-5.6-luna", "priority", 0.564),
        ("gpt-5.6-luna", "fast", 0.564),
    ],
)
def test_calculate_cost_from_usage_gpt_5_6_long_context(
    model: str,
    service_tier: str | None,
    expected_cost: float,
) -> None:
    usage = UsageTokens(
        input_tokens=300_000.0,
        output_tokens=100_000.0,
        cached_input_tokens=50_000.0,
    )

    cost = calculate_cost_from_usage(usage, DEFAULT_PRICING_MODELS[model], service_tier=service_tier)

    assert cost == pytest.approx(expected_cost)


@pytest.mark.parametrize(
    ("model", "standard_input_rate", "long_context_input_rate"),
    [
        ("gpt-5.6-sol", 5.0, 10.0),
        ("gpt-5.6-terra", 2.0, 4.0),
        ("gpt-5.6-luna", 0.2, 0.4),
    ],
)
def test_calculate_cost_from_usage_gpt_5_6_uses_272k_long_context_boundary(
    model: str,
    standard_input_rate: float,
    long_context_input_rate: float,
) -> None:
    price = DEFAULT_PRICING_MODELS[model]

    at_boundary = calculate_cost_from_usage(UsageTokens(input_tokens=272_000.0, output_tokens=0.0), price)
    above_boundary = calculate_cost_from_usage(UsageTokens(input_tokens=272_001.0, output_tokens=0.0), price)

    assert at_boundary == pytest.approx(272_000 / 1_000_000 * standard_input_rate)
    assert above_boundary == pytest.approx(272_001 / 1_000_000 * long_context_input_rate)


@pytest.mark.parametrize(
    ("model", "cached_input_tokens", "expected_cost"),
    [
        ("gpt-5.5", 50_000.0, 7.05),
        ("gpt-5.5-pro", 0.0, 45.0),
    ],
)
def test_calculate_cost_from_usage_gpt_5_5_long_context(
    model: str,
    cached_input_tokens: float,
    expected_cost: float,
) -> None:
    usage = UsageTokens(input_tokens=300_000.0, output_tokens=100_000.0, cached_input_tokens=cached_input_tokens)

    cost = calculate_cost_from_usage(usage, DEFAULT_PRICING_MODELS[model])

    assert cost == pytest.approx(expected_cost)


@pytest.mark.parametrize(
    ("model", "cached_input_tokens", "expected_cost"),
    [
        ("gpt-5.5", 50_000.0, 3.525),
        ("gpt-5.4", 50_000.0, 1.7625),
        ("gpt-5.4-pro", 0.0, 22.5),
    ],
)
def test_calculate_cost_from_usage_long_context_flex_uses_published_rates(
    model: str,
    cached_input_tokens: float,
    expected_cost: float,
) -> None:
    usage = UsageTokens(input_tokens=300_000.0, output_tokens=100_000.0, cached_input_tokens=cached_input_tokens)

    cost = calculate_cost_from_usage(usage, DEFAULT_PRICING_MODELS[model], service_tier="flex")

    assert cost == pytest.approx(expected_cost)


@pytest.mark.parametrize(
    ("model", "input_rate", "cached_input_rate", "output_rate"),
    [
        ("gpt-image-2", 5.0, 2.0, 30.0),
        ("gpt-image-1.5", 5.0, 2.0, 32.0),
        ("gpt-image-1", 5.0, 2.5, 40.0),
        ("gpt-image-1-mini", 2.0, 0.25, 8.0),
    ],
)
def test_calculate_cost_from_usage_uses_model_specific_image_prices(
    model: str,
    input_rate: float,
    cached_input_rate: float,
    output_rate: float,
) -> None:
    usage = UsageTokens(input_tokens=1_000_000.0, output_tokens=1_000_000.0, cached_input_tokens=100_000.0)
    price = DEFAULT_PRICING_MODELS[model]

    breakdown = calculate_cost_breakdown_from_usage(usage, price)

    assert breakdown is not None
    assert breakdown.input_usd == pytest.approx(0.9 * input_rate)
    assert breakdown.cached_input_usd == pytest.approx(0.1 * cached_input_rate)
    assert breakdown.output_usd == pytest.approx(output_rate)


def test_calculate_cost_from_usage_service_tier_trims_whitespace():
    usage = UsageTokens(input_tokens=1_000_000.0, output_tokens=1_000_000.0)
    priority_price = DEFAULT_PRICING_MODELS["gpt-5.4"]
    flex_price = DEFAULT_PRICING_MODELS["gpt-5.4-mini"]

    priority_cost = calculate_cost_from_usage(usage, priority_price, service_tier=" priority ")
    flex_cost = calculate_cost_from_usage(usage, flex_price, service_tier=" flex ")

    assert priority_cost == pytest.approx(35.0)
    assert flex_cost == pytest.approx(2.625)


def test_calculate_cost_from_usage_legacy_gpt_5_service_tiers() -> None:
    usage = UsageTokens(input_tokens=1_000_000.0, output_tokens=1_000_000.0)

    gpt_5_priority = calculate_cost_from_usage(usage, DEFAULT_PRICING_MODELS["gpt-5"], service_tier="priority")
    gpt_5_1_flex = calculate_cost_from_usage(usage, DEFAULT_PRICING_MODELS["gpt-5.1"], service_tier="flex")
    gpt_5_2_priority = calculate_cost_from_usage(usage, DEFAULT_PRICING_MODELS["gpt-5.2"], service_tier="priority")
    gpt_5_2_flex = calculate_cost_from_usage(usage, DEFAULT_PRICING_MODELS["gpt-5.2"], service_tier="flex")

    assert gpt_5_priority == pytest.approx(22.5)
    assert gpt_5_1_flex == pytest.approx(5.625)
    assert gpt_5_2_priority == pytest.approx(31.5)
    assert gpt_5_2_flex == pytest.approx(7.875)


def test_calculate_cost_from_usage_unsupported_tiers_fall_back_to_standard():
    usage = UsageTokens(input_tokens=1_000_000.0, output_tokens=1_000_000.0)
    codex_mini = DEFAULT_PRICING_MODELS["gpt-5.1-codex-mini"]
    gpt_5_3_chat = DEFAULT_PRICING_MODELS["gpt-5.3-chat-latest"]
    gpt_5_2_chat = DEFAULT_PRICING_MODELS["gpt-5.2-chat-latest"]

    codex_mini_priority = calculate_cost_from_usage(usage, codex_mini, service_tier="priority")
    codex_mini_flex = calculate_cost_from_usage(usage, codex_mini, service_tier="flex")
    gpt_5_3_chat_priority = calculate_cost_from_usage(usage, gpt_5_3_chat, service_tier="priority")
    gpt_5_2_chat_priority = calculate_cost_from_usage(usage, gpt_5_2_chat, service_tier="priority")
    gpt_5_2_chat_flex = calculate_cost_from_usage(usage, gpt_5_2_chat, service_tier="flex")

    assert codex_mini_priority == pytest.approx(2.25)
    assert codex_mini_flex == pytest.approx(2.25)
    assert gpt_5_3_chat_priority == pytest.approx(15.75)
    assert gpt_5_2_chat_priority == pytest.approx(15.75)
    assert gpt_5_2_chat_flex == pytest.approx(15.75)


def test_calculate_cost_from_usage_gpt_5_2_codex_priority():
    usage = UsageTokens(input_tokens=1_000_000.0, output_tokens=1_000_000.0)
    price = DEFAULT_PRICING_MODELS["gpt-5.2-codex"]

    cost = calculate_cost_from_usage(usage, price, service_tier="priority")

    assert cost == pytest.approx(31.5)


def test_calculate_cost_from_usage_gpt_5_4_pro_flex():
    usage = UsageTokens(input_tokens=200_000.0, output_tokens=1_000_000.0)
    price = DEFAULT_PRICING_MODELS["gpt-5.4-pro"]

    cost = calculate_cost_from_usage(usage, price, service_tier="flex")

    assert cost == pytest.approx(93.0)


def test_calculate_cost_from_usage_gpt_5_4_long_context():
    usage = UsageTokens(
        input_tokens=300_000.0,
        output_tokens=100_000.0,
        cached_input_tokens=50_000.0,
    )
    price = DEFAULT_PRICING_MODELS["gpt-5.4"]

    cost = calculate_cost_from_usage(usage, price)

    expected = (250_000 / 1_000_000) * 5.0 + (50_000 / 1_000_000) * 0.5 + (100_000 / 1_000_000) * 22.5
    assert cost == pytest.approx(expected)


def test_calculate_cost_from_usage_gpt_5_4_long_context_flex():
    usage = UsageTokens(
        input_tokens=300_000.0,
        output_tokens=100_000.0,
        cached_input_tokens=50_000.0,
    )
    price = DEFAULT_PRICING_MODELS["gpt-5.4"]

    cost = calculate_cost_from_usage(usage, price, service_tier="flex")

    expected = (250_000 / 1_000_000) * 2.5 + (50_000 / 1_000_000) * 0.25 + (100_000 / 1_000_000) * 11.25
    assert cost == pytest.approx(expected)


def test_calculate_cost_from_usage_gpt_5_4_mini():
    usage = UsageTokens(
        input_tokens=1_000_000.0,
        output_tokens=1_000_000.0,
        cached_input_tokens=100_000.0,
    )
    price = DEFAULT_PRICING_MODELS["gpt-5.4-mini"]

    cost = calculate_cost_from_usage(usage, price)

    expected = (900_000 / 1_000_000) * 0.75 + (100_000 / 1_000_000) * 0.075 + (1_000_000 / 1_000_000) * 4.5
    assert cost == pytest.approx(expected)


def test_calculate_cost_from_usage_gpt_5_4_nano():
    usage = UsageTokens(
        input_tokens=1_000_000.0,
        output_tokens=1_000_000.0,
        cached_input_tokens=100_000.0,
    )
    price = DEFAULT_PRICING_MODELS["gpt-5.4-nano"]

    cost = calculate_cost_from_usage(usage, price)

    expected = (900_000 / 1_000_000) * 0.20 + (100_000 / 1_000_000) * 0.02 + (1_000_000 / 1_000_000) * 1.25
    assert cost == pytest.approx(expected)


def test_calculate_costs_aggregates_by_model():
    items = [
        CostItem(model="gpt-5.1", usage=UsageTokens(input_tokens=1000.0, output_tokens=1000.0)),
        CostItem(model="gpt-5.1-variant", usage=UsageTokens(input_tokens=2000.0, output_tokens=1000.0)),
    ]
    result = calculate_costs(items, DEFAULT_PRICING_MODELS, DEFAULT_MODEL_ALIASES)
    assert result.currency == "USD"
    by_model = {entry.model: entry.usd for entry in result.by_model}
    assert "gpt-5.1" in by_model
    assert by_model["gpt-5.1"] > 0


def test_calculate_costs_uses_service_tier():
    items = [
        CostItem(
            model="gpt-5.4",
            service_tier="priority",
            usage=UsageTokens(input_tokens=1_000_000.0, output_tokens=1_000_000.0),
        ),
    ]

    result = calculate_costs(items, DEFAULT_PRICING_MODELS, DEFAULT_MODEL_ALIASES)

    assert result.total_usd_7d == pytest.approx(35.0)


@pytest.mark.parametrize(
    "tier, short_cost, long_cost",
    [
        (None, 6.2, 12.8),
        ("fast", 12.4, 25.6),
        ("priority", 12.4, 25.6),
        ("flex", 3.1, 6.4),
    ],
)
def test_astra_prices_cache_reads_writes_and_long_context(tier, short_cost, long_cost):
    pricing = get_pricing_for_model("GPT-6-ASTRA-2026-09-04")
    assert pricing is not None
    price = pricing[1]
    for input_tokens, cached, expected in [(200_000, 100_000, short_cost), (300_000, 50_000, long_cost)]:
        usage = ResponseUsage.model_validate(
            {
                "input_tokens": input_tokens,
                "output_tokens": 100_000,
                "input_tokens_details": {"cached_tokens": cached, "cache_write_tokens": 40_000},
            }
        )
        assert calculate_cost_from_usage(usage, price, service_tier=tier) == pytest.approx(expected)


@pytest.mark.parametrize("tier, multiplier", [(None, 1), ("fast", 2), ("flex", 0.5)])
def test_astra_long_context_boundary_includes_cache_reads_and_writes(tier, multiplier):
    price = DEFAULT_PRICING_MODELS["gpt-6-astra"]
    at = UsageTokens(272_000, 100_000, 100_000, 40_000)
    above = UsageTokens(272_001, 100_000, 100_000, 40_000)
    assert calculate_cost_from_usage(at, price, service_tier=tier) == pytest.approx(6.92 * multiplier)
    assert calculate_cost_from_usage(above, price, service_tier=tier) == pytest.approx(11.34002 * multiplier)


@pytest.mark.parametrize(
    ("model", "short_cost", "long_cost"),
    [
        ("gpt-6.1-sol", 1.23, 2.55),
        ("gpt-6-sol", 1.24, 2.56),
        ("gpt-6-luna", 0.062, 0.128),
    ],
)
def test_gpt_6_prices_include_cache_writes_and_long_context(model: str, short_cost: float, long_cost: float) -> None:
    price = DEFAULT_PRICING_MODELS[model]
    short = UsageTokens(200_000, 100_000, 100_000, 40_000)
    long = UsageTokens(300_000, 100_000, 50_000, 40_000)

    assert calculate_cost_from_usage(short, price) == pytest.approx(short_cost)
    assert calculate_cost_from_usage(long, price) == pytest.approx(long_cost)


@pytest.mark.parametrize(
    ("model", "standard_cost"),
    [
        ("gpt-6.1-sol", 1.23),
        ("gpt-6-sol", 1.24),
        ("gpt-6-luna", 0.062),
    ],
)
def test_gpt_6_fast_and_flex_prices_scale_standard(model: str, standard_cost: float) -> None:
    usage = UsageTokens(200_000, 100_000, 100_000, 40_000)
    price = DEFAULT_PRICING_MODELS[model]

    assert calculate_cost_from_usage(usage, price, service_tier="fast") == pytest.approx(standard_cost * 2)
    assert calculate_cost_from_usage(usage, price, service_tier="priority") == pytest.approx(standard_cost * 2)
    assert calculate_cost_from_usage(usage, price, service_tier="flex") == pytest.approx(standard_cost * 0.5)


def test_astra_ultrafast_prices_include_long_context_cache_writes() -> None:
    price = DEFAULT_PRICING_MODELS["gpt-6-astra"]

    short = UsageTokens(200_000, 100_000, 100_000, 40_000)
    long = UsageTokens(300_000, 100_000, 50_000, 40_000)

    assert calculate_cost_from_usage(short, price, service_tier="ultrafast") == pytest.approx(37.2)
    assert calculate_cost_from_usage(long, price, service_tier="ultrafast") == pytest.approx(76.8)
    assert calculate_cost_from_usage(UsageTokens(0, 1_000_000), price, service_tier="ultrafast") == pytest.approx(300)


@pytest.mark.parametrize(
    ("model", "tier", "short_cost", "long_cost"),
    [
        ("gpt-6.3-astra", None, 4.92, 10.2),
        ("gpt-6.3-astra", "fast", 9.84, 20.4),
        ("gpt-6.3-astra", "priority", 9.84, 20.4),
        # GPT-6.3 Astra does not support Flex or Ultrafast; fall back to Standard.
        ("gpt-6.3-astra", "flex", 4.92, 10.2),
        ("gpt-6.3-astra", "ultrafast", 4.92, 10.2),
        ("gpt-6.2-astra", None, 4.92, 10.2),
        ("gpt-6.2-astra", "fast", 9.84, 20.4),
        ("gpt-6.2-astra", "ultrafast", 14.76, 30.6),
        ("gpt-6.2-astra", "flex", 4.92, 10.2),
        ("gpt-6.2-sol", None, 1.23, 2.55),
        ("gpt-6.2-sol", "fast", 2.46, 5.1),
        ("gpt-6.2-sol", "ultrafast", 3.69, 7.65),
        ("gpt-6.2-sol", "flex", 1.23, 2.55),
        ("gpt-6.1-terra", None, 0.615, 1.275),
        ("gpt-6.1-terra", "fast", 1.23, 2.55),
        ("gpt-6.1-terra", "flex", 0.3075, 0.6375),
        ("gpt-6.1-sol", "ultrafast", 7.38, 15.3),
    ],
)
def test_december_2026_gpt6_family_pricing_and_tiers(
    model: str,
    tier: str | None,
    short_cost: float,
    long_cost: float,
) -> None:
    price = DEFAULT_PRICING_MODELS[model]
    short = UsageTokens(200_000, 100_000, 100_000, 40_000)
    long = UsageTokens(300_000, 100_000, 50_000, 40_000)

    assert calculate_cost_from_usage(short, price, service_tier=tier) == pytest.approx(short_cost)
    assert calculate_cost_from_usage(long, price, service_tier=tier) == pytest.approx(long_cost)


@pytest.mark.parametrize(
    "model, expected",
    [
        ("gpt-5.6-sol", 3.6),
        ("gpt-5.6-terra", 1.44),
        ("gpt-5.6-luna", 0.144),
        ("gpt-daybreak-blue-latest", 3.6),
        ("gpt-daybreak-red-latest", 9.0),
        ("gpt-5.6-cyber", 9.0),
        ("gpt-5.5-cyber", 8.875),
        ("chat-latest", 3.55),
        ("gpt-5-mini", 0.2275),
        ("gpt-5-nano", 0.0455),
        ("gpt-5-pro", 15),
        ("gpt-5.2-pro", 21),
        ("gpt-4.1", 1.05),
        ("gpt-4.1-mini", 0.21),
        ("gpt-4.1-nano", 0.0525),
        ("gpt-4o", 1.375),
        ("gpt-4o-2024-05-13", 2.5),
        ("gpt-4o-mini", 0.0825),
        ("o1", 8.25),
        ("o1-pro", 90),
        ("o3", 1.05),
        ("o3-pro", 12),
        ("o3-mini", 0.605),
        ("o4-mini", 0.5775),
        ("gpt-5-search-api", 1.1375),
    ],
)
def test_current_models_price_mixed_usage(model, expected):
    pricing = get_pricing_for_model(model)
    assert pricing is not None
    price = pricing[1]
    assert calculate_cost_from_usage(UsageTokens(200_000, 100_000, 100_000, 40_000), price) == pytest.approx(expected)


@pytest.mark.parametrize(
    "cached, writes, expected",
    [
        (200, 200, 0.0001),
        (50, 200, 0.000675),
        (-5, -10, 0.001),
    ],
)
def test_cache_writes_cannot_overlap_reads_or_exceed_input(cached, writes, expected):
    usage = UsageTokens(100, 0, cached, writes)
    assert calculate_cost_from_usage(usage, DEFAULT_PRICING_MODELS["gpt-6-astra"]) == pytest.approx(expected)


def test_gpt_5_4_flex_cached_input_matches_published_rate():
    usage = UsageTokens(200_000, 100_000, 100_000)
    assert calculate_cost_from_usage(usage, DEFAULT_PRICING_MODELS["gpt-5.4"], service_tier="flex") == pytest.approx(
        0.888
    )
