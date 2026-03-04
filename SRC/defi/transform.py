from __future__ import annotations

import pandas as pd


def _monthly_defillama(df: pd.DataFrame) -> pd.DataFrame:
    x = df.copy()
    x = x.set_index("date").sort_index()
    monthly = x.resample("ME").agg(
        monthly_fees_usd=("fees_usd", "sum"),
        monthly_revenue_usd=("revenue_usd", "sum"),
        month_end_tvl_usd=("tvl_usd", "last"),
    )
    return monthly.reset_index()


def _monthly_coingecko(df: pd.DataFrame) -> pd.DataFrame:
    x = df.copy()
    x = x.set_index("date").sort_index()
    agg_map = {
        "month_end_price_usd": ("price_usd", "last"),
        "month_end_market_cap_usd": ("market_cap_usd", "last"),
    }
    if "volume_usd" in x.columns:
        agg_map["volume_usd"] = ("volume_usd", "sum")
    monthly = x.resample("ME").agg(**agg_map)
    return monthly.reset_index()


def _monthly_treasury(df: pd.DataFrame, month_index: pd.Series) -> pd.Series:
    t = df.copy()
    if "date" in t.columns and t["date"].notna().any():
        t = t.dropna(subset=["date"]).set_index("date").sort_index()
        ts = t["treasury_usd"].resample("ME").last()
        out = ts.reindex(month_index, method="ffill")
    else:
        value = float(t["treasury_usd"].dropna().iloc[-1]) if t["treasury_usd"].notna().any() else 0.0
        out = pd.Series(value, index=month_index)
    return out


def build_data_mart(
    defillama_df: pd.DataFrame,
    coingecko_df: pd.DataFrame,
    treasury_df: pd.DataFrame | None = None,
) -> pd.DataFrame:
    if defillama_df.empty or coingecko_df.empty:
        return pd.DataFrame()

    monthly_dl = _monthly_defillama(defillama_df)
    monthly_cg = _monthly_coingecko(coingecko_df)

    mart = monthly_dl.merge(monthly_cg, on="date", how="outer").sort_values("date")
    mart = mart.drop_duplicates(subset=["date"], keep="last").reset_index(drop=True)

    if treasury_df is not None and not treasury_df.empty and "treasury_usd" in treasury_df.columns:
        mart["treasury_usd"] = _monthly_treasury(treasury_df, mart["date"]).values
    else:
        mart["treasury_usd"] = pd.NA

    return mart
