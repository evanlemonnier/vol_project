from __future__ import annotations

import numpy as np
import pandas as pd

from .constants import BurnMode


def _safe_div(numer: pd.Series | float, denom: pd.Series | float) -> pd.Series | float:
    if isinstance(numer, pd.Series) or isinstance(denom, pd.Series):
        n = numer if isinstance(numer, pd.Series) else pd.Series(numer, index=denom.index)  # type: ignore[arg-type]
        d = denom if isinstance(denom, pd.Series) else pd.Series(denom, index=n.index)  # type: ignore[arg-type]
        out = n / d.replace({0: np.nan})
        return out
    if denom == 0:
        return np.nan
    return numer / denom


def compute_kpis(
    data_mart: pd.DataFrame,
    treasury_manual_usd: float,
    burn_mode: str,
    burn_fixed_usd: float,
    burn_rate_pct: float,
) -> tuple[pd.DataFrame, dict[str, float | str]]:
    if data_mart.empty:
        return data_mart.copy(), {}

    df = data_mart.copy().sort_values("date")

    df["annualized_revenue_usd"] = df["monthly_revenue_usd"] * 12.0
    df["revenue_growth_mom_pct"] = df["monthly_revenue_usd"].pct_change() * 100.0
    df["revenue_tvl_ratio"] = _safe_div(df["monthly_revenue_usd"], df["month_end_tvl_usd"])
    df["mc_rev_multiple"] = _safe_div(df["month_end_market_cap_usd"], df["annualized_revenue_usd"])

    if "treasury_usd" in df.columns and df["treasury_usd"].notna().any():
        treasury_series = df["treasury_usd"].ffill().fillna(treasury_manual_usd)
    else:
        treasury_series = pd.Series(treasury_manual_usd, index=df.index, dtype=float)
    df["treasury_used_usd"] = treasury_series.astype(float)

    if burn_mode == BurnMode.PCT_REVENUE:
        df["burn_usd"] = (burn_rate_pct / 100.0) * df["monthly_revenue_usd"].clip(lower=0.0)
    else:
        df["burn_usd"] = float(max(0.0, burn_fixed_usd))

    df["runway_months"] = _safe_div(df["treasury_used_usd"], df["burn_usd"])
    df.loc[df["burn_usd"] <= 0.0, "runway_months"] = np.inf

    latest = df.iloc[-1]
    snapshot = {
        "monthly_revenue_usd": float(latest.get("monthly_revenue_usd", np.nan)),
        "monthly_fees_usd": float(latest.get("monthly_fees_usd", np.nan)),
        "revenue_growth_mom_pct": float(latest.get("revenue_growth_mom_pct", np.nan)),
        "annualized_revenue_usd": float(latest.get("annualized_revenue_usd", np.nan)),
        "revenue_tvl_ratio": float(latest.get("revenue_tvl_ratio", np.nan)),
        "mc_rev_multiple": float(latest.get("mc_rev_multiple", np.nan)),
        "tvl_usd": float(latest.get("month_end_tvl_usd", np.nan)),
        "market_cap_usd": float(latest.get("month_end_market_cap_usd", np.nan)),
        "treasury_usd": float(latest.get("treasury_used_usd", np.nan)),
        "burn_usd": float(latest.get("burn_usd", np.nan)),
        "runway_months": float(latest.get("runway_months", np.nan)),
    }
    return df, snapshot
