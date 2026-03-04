from __future__ import annotations

import pandas as pd

from .sources_binance import PremiumSnapshot


def build_daily_panel(
    symbol: str,
    funding_history: pd.DataFrame,
    basis_history: pd.DataFrame,
    snapshot: PremiumSnapshot,
) -> pd.DataFrame:
    if funding_history.empty and basis_history.empty:
        return pd.DataFrame(
            columns=["date", "symbol", "funding_rate", "mark_price", "index_price", "basis_bps"]
        )

    f = funding_history.copy()
    if not f.empty:
        f["date"] = pd.to_datetime(f["funding_time"]).dt.normalize()
        f = f.groupby("date", as_index=False)["funding_rate"].mean()
        f["symbol"] = symbol
    else:
        f = pd.DataFrame(columns=["date", "funding_rate", "symbol"])

    b = basis_history.copy()
    if b.empty:
        b = pd.DataFrame(columns=["date", "basis_bps", "symbol"])
    else:
        b["date"] = pd.to_datetime(b["date"]).dt.normalize()
        b = b[["date", "basis_bps", "symbol"]]

    df = pd.merge(f, b, on=["date", "symbol"], how="outer")
    df = df.sort_values("date")
    df["mark_price"] = pd.NA
    df["index_price"] = pd.NA

    snap_date = pd.to_datetime(snapshot.snapshot_time).normalize()
    mask = df["date"] == snap_date
    if mask.any():
        df.loc[mask, "mark_price"] = snapshot.mark_price
        df.loc[mask, "index_price"] = snapshot.index_price
        if pd.isna(df.loc[mask, "basis_bps"]).all():
            df.loc[mask, "basis_bps"] = snapshot.basis_bps
    else:
        df = pd.concat(
            [
                df,
                pd.DataFrame(
                    [
                        {
                            "date": snap_date,
                            "symbol": symbol,
                            "funding_rate": snapshot.last_funding_rate,
                            "basis_bps": snapshot.basis_bps,
                            "mark_price": snapshot.mark_price,
                            "index_price": snapshot.index_price,
                        }
                    ]
                ),
            ],
            ignore_index=True,
        )

    df["funding_rate"] = pd.to_numeric(df["funding_rate"], errors="coerce")
    df["basis_bps"] = pd.to_numeric(df["basis_bps"], errors="coerce")
    df["mark_price"] = pd.to_numeric(df["mark_price"], errors="coerce")
    df["index_price"] = pd.to_numeric(df["index_price"], errors="coerce")
    df = df.drop_duplicates(subset=["date", "symbol"], keep="last")
    df = df.sort_values(["symbol", "date"]).reset_index(drop=True)
    return df

