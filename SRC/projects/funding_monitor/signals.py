from __future__ import annotations

import numpy as np
import pandas as pd

from . import config


def _percentile_rank(series: pd.Series) -> pd.Series:
    valid = pd.to_numeric(series, errors="coerce")
    return valid.rank(method="average", pct=True) * 100.0


def _add_symbol_signals(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["funding_pct"] = _percentile_rank(out["funding_rate"])
    out["basis_pct"] = _percentile_rank(out["basis_bps"])

    if out["funding_rate"].notna().sum() < config.MIN_OBS_FOR_SIGNALS or out["basis_bps"].notna().sum() < config.MIN_OBS_FOR_SIGNALS:
        out["funding_p10"] = np.nan
        out["funding_p90"] = np.nan
        out["basis_p10"] = np.nan
        out["basis_p90"] = np.nan
        out["regime"] = "neutral"
        return out

    funding_p10 = out["funding_rate"].quantile(config.FUNDING_QUANTILE_LOW)
    funding_p90 = out["funding_rate"].quantile(config.FUNDING_QUANTILE_HIGH)
    basis_p10 = out["basis_bps"].quantile(config.BASIS_QUANTILE_LOW)
    basis_p90 = out["basis_bps"].quantile(config.BASIS_QUANTILE_HIGH)

    out["funding_p10"] = funding_p10
    out["funding_p90"] = funding_p90
    out["basis_p10"] = basis_p10
    out["basis_p90"] = basis_p90

    out["regime"] = np.select(
        [
            (out["funding_rate"] >= funding_p90) & (out["basis_bps"] >= basis_p90),
            (out["funding_rate"] <= funding_p10) & (out["basis_bps"] <= basis_p10),
        ],
        ["crowded_long", "crowded_short"],
        default="neutral",
    )
    return out


def add_signals(panel: pd.DataFrame) -> pd.DataFrame:
    if panel.empty:
        return panel.copy()

    chunks: list[pd.DataFrame] = []
    for symbol, grp in panel.groupby("symbol", sort=True):
        g = grp.sort_values("date").reset_index(drop=True)
        chunks.append(_add_symbol_signals(g))
    return pd.concat(chunks, ignore_index=True).sort_values(["symbol", "date"]).reset_index(drop=True)


def build_latest_summary(panel: pd.DataFrame) -> pd.DataFrame:
    if panel.empty:
        return pd.DataFrame(
            columns=[
                "symbol",
                "date",
                "funding_rate",
                "basis_bps",
                "funding_pct",
                "basis_pct",
                "regime",
                "mark_price",
                "index_price",
            ]
        )

    latest = (
        panel.sort_values("date")
        .groupby("symbol", as_index=False)
        .tail(1)
        .sort_values("symbol")
        .reset_index(drop=True)
    )
    return latest[
        [
            "symbol",
            "date",
            "funding_rate",
            "basis_bps",
            "funding_pct",
            "basis_pct",
            "regime",
            "mark_price",
            "index_price",
        ]
    ]

