from __future__ import annotations

from dataclasses import dataclass


DEFILLAMA_SUFFIX = "_defillama.csv"
COINGECKO_SUFFIX = "_coingecko.csv"
TREASURY_SUFFIX = "_treasury.csv"

REQUIRED_DEFILLAMA = ("date", "fees_usd", "revenue_usd", "tvl_usd")
REQUIRED_COINGECKO = ("date", "price_usd", "market_cap_usd")
OPTIONAL_COINGECKO = ("volume_usd",)
REQUIRED_TREASURY = ("treasury_usd",)

COLUMN_SYNONYMS = {
    "date": ("date", "timestamp", "day", "month"),
    "fees_usd": ("fees_usd", "fees", "protocol_fees", "fee_usd"),
    "revenue_usd": ("revenue_usd", "revenue", "protocol_revenue", "rev_usd"),
    "tvl_usd": ("tvl_usd", "tvl", "total_value_locked", "tvl_usd_total"),
    "price_usd": ("price_usd", "price", "token_price", "close"),
    "market_cap_usd": ("market_cap_usd", "market_cap", "mcap", "marketcap"),
    "volume_usd": ("volume_usd", "volume", "trading_volume"),
    "treasury_usd": ("treasury_usd", "treasury", "treasury_value"),
}


DATASET_REQUIRED = {
    "defillama": REQUIRED_DEFILLAMA,
    "coingecko": REQUIRED_COINGECKO,
    "treasury": REQUIRED_TREASURY,
}

DATASET_OPTIONAL = {
    "defillama": (),
    "coingecko": OPTIONAL_COINGECKO,
    "treasury": ("date",),
}


DATA_MART_COLUMNS = (
    "date",
    "monthly_fees_usd",
    "monthly_revenue_usd",
    "month_end_tvl_usd",
    "month_end_market_cap_usd",
    "month_end_price_usd",
    "volume_usd",
    "treasury_usd",
)


PRESET_SCENARIOS = {
    "bear": {"revenue_shock_pct": -40.0, "tvl_shock_pct": -35.0, "market_cap_shock_pct": -45.0, "burn_adjustment_pct": 20.0},
    "base": {"revenue_shock_pct": 0.0, "tvl_shock_pct": 0.0, "market_cap_shock_pct": 0.0, "burn_adjustment_pct": 0.0},
    "bull": {"revenue_shock_pct": 35.0, "tvl_shock_pct": 30.0, "market_cap_shock_pct": 40.0, "burn_adjustment_pct": -20.0},
}


@dataclass(frozen=True)
class BurnMode:
    FIXED = "Fixed burn (USD/month)"
    PCT_REVENUE = "Burn as % of revenue"
