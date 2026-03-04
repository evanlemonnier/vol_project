from __future__ import annotations

import numpy as np

from .constants import PRESET_SCENARIOS


def apply_scenario(
    base_revenue_usd: float,
    base_tvl_usd: float,
    base_market_cap_usd: float,
    base_burn_usd: float,
    base_treasury_usd: float,
    revenue_shock_pct: float,
    tvl_shock_pct: float,
    market_cap_shock_pct: float,
    burn_adjustment_pct: float,
) -> dict[str, float]:
    stressed_revenue = base_revenue_usd * (1.0 + revenue_shock_pct / 100.0)
    stressed_tvl = base_tvl_usd * (1.0 + tvl_shock_pct / 100.0)
    stressed_market_cap = base_market_cap_usd * (1.0 + market_cap_shock_pct / 100.0)
    stressed_burn = max(0.0, base_burn_usd * (1.0 + burn_adjustment_pct / 100.0))

    stressed_annualized_revenue = stressed_revenue * 12.0
    stressed_multiple = np.nan if stressed_annualized_revenue <= 0 else stressed_market_cap / stressed_annualized_revenue
    stressed_runway = np.inf if stressed_burn <= 0 else base_treasury_usd / stressed_burn
    stressed_rev_tvl = np.nan if stressed_tvl <= 0 else stressed_revenue / stressed_tvl

    return {
        "stressed_monthly_revenue_usd": stressed_revenue,
        "stressed_tvl_usd": stressed_tvl,
        "stressed_market_cap_usd": stressed_market_cap,
        "stressed_burn_usd": stressed_burn,
        "stressed_annualized_revenue": stressed_annualized_revenue,
        "stressed_multiple": stressed_multiple,
        "stressed_runway": stressed_runway,
        "stressed_revenue_tvl_ratio": stressed_rev_tvl,
    }


def preset(name: str) -> dict[str, float]:
    return PRESET_SCENARIOS.get(name, PRESET_SCENARIOS["base"]).copy()
