from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

import pandas as pd

from .config import CACHE_BACKFILL_DAYS, FRED_SERIES_VIX


# =============================================================================
# 1) DATA SOURCES
# =============================================================================
def _ensure_datetime_index(df: pd.DataFrame) -> pd.DataFrame:
    """Standardize index as sorted, unique datetime index."""
    df = df.copy()
    df.index = pd.to_datetime(df.index)
    df = df[~df.index.duplicated(keep="last")]
    return df.sort_index()


def _read_cached_csv_with_date_index(path: Path) -> pd.DataFrame:
    """
    Read a cached CSV and return a DataFrame indexed by datetime.
    Accepts multiple possible date column names for backward compatibility.

    Supported date columns: Date, DATE, observation_date
    """
    df = pd.read_csv(path)

    date_col = None
    for c in ["Date", "DATE", "observation_date"]:
        if c in df.columns:
            date_col = c
            break

    if date_col is None:
        raise ValueError(f"Cache file has no date column. Columns={list(df.columns)} path={path}")

    df[date_col] = pd.to_datetime(df[date_col])
    df = df.set_index(date_col)
    df.index.name = "Date"
    return _ensure_datetime_index(df)


# -----------------------------
# 1.1 Download: Stooq (range)
# -----------------------------
def load_stooq_daily_range(symbol: str, start: date | None = None, end: date | None = None) -> pd.DataFrame:
    """
    Stooq downloader via pandas-datareader with start/end (true incremental).
    Output: DataFrame indexed by Date with title-case columns.
    """
    try:
        from pandas_datareader import data as pdr
    except ImportError as e:
        raise ImportError("Missing dependency: pandas-datareader. Install it via requirements.txt") from e

    df = pdr.DataReader(symbol, "stooq", start, end)
    df.columns = [c.strip().title() for c in df.columns]
    return _ensure_datetime_index(df)


# -----------------------------
# 1.2 Download: FRED VIX (range)
# -----------------------------
def load_fred_vix_range(start: date | None = None, end: date | None = None) -> pd.Series:
    """
    FRED VIX downloader via pandas-datareader with start/end (true incremental).
    Output: Series indexed by Date, named 'VIX'
    """
    try:
        from pandas_datareader import data as pdr
    except ImportError as e:
        raise ImportError("Missing dependency: pandas-datareader. Install it via requirements.txt") from e

    df = pdr.DataReader(FRED_SERIES_VIX, "fred", start, end)
    df = _ensure_datetime_index(df)
    return df[FRED_SERIES_VIX].rename("VIX")


# -----------------------------
# 1.3 Cache: Stooq
# -----------------------------
def load_or_update_cached_stooq(symbol: str, raw_dir: Path) -> pd.DataFrame:
    """
    Cached Stooq loader:
    - reads existing raw CSV if present (flexible date col)
    - downloads only missing range (+ backfill)
    - merges + dedupes + saves back in normalized schema: Date + OHLCV...
    """
    raw_dir.mkdir(parents=True, exist_ok=True)
    safe = symbol.replace("^", "").replace("/", "_").replace(".", "_")
    cache_path = raw_dir / f"{safe}_stooq_daily.csv"

    today = date.today()

    if cache_path.exists():
        old = _read_cached_csv_with_date_index(cache_path)

        last_date = old.index.max().date()
        start = last_date - timedelta(days=CACHE_BACKFILL_DAYS)
        if start > today:
            start = today

        new = load_stooq_daily_range(symbol, start=start, end=today)
        merged = pd.concat([old, new], axis=0)
        merged = _ensure_datetime_index(merged)
    else:
        merged = load_stooq_daily_range(symbol, start=None, end=today)

    # Save normalized cache with Date column
    out = merged.reset_index()
    out.rename(columns={out.columns[0]: "Date"}, inplace=True)
    out.to_csv(cache_path, index=False)

    return merged


# -----------------------------
# 1.4 Cache: FRED VIX (robust)
# -----------------------------
def load_or_update_cached_vix(raw_dir: Path) -> pd.Series:
    """
    Cached FRED VIX loader (robust to old cache schemas).
    Cache schema normalized to: Date, VIX
    """
    raw_dir.mkdir(parents=True, exist_ok=True)
    cache_path = raw_dir / f"{FRED_SERIES_VIX}_fred_daily.csv"
    today = date.today()

    if cache_path.exists():
        old = _read_cached_csv_with_date_index(cache_path)

        # Ensure 'VIX' column exists (handle legacy 'VIXCLS')
        if "VIX" not in old.columns:
            if FRED_SERIES_VIX in old.columns:
                old = old.rename(columns={FRED_SERIES_VIX: "VIX"})
            else:
                raise ValueError(f"Cache file missing VIX column. Columns={list(old.columns)} path={cache_path}")

        last_date = old.index.max().date()
        start = last_date - timedelta(days=CACHE_BACKFILL_DAYS)
        if start > today:
            start = today

        new = load_fred_vix_range(start=start, end=today).to_frame("VIX")
        new = _ensure_datetime_index(new)

        merged = pd.concat([old[["VIX"]], new], axis=0)
        merged = _ensure_datetime_index(merged)
    else:
        merged = load_fred_vix_range(start=None, end=today).to_frame("VIX")
        merged = _ensure_datetime_index(merged)

    # Save normalized cache: Date, VIX
    out = merged.reset_index()
    out.rename(columns={out.columns[0]: "Date"}, inplace=True)
    out.to_csv(cache_path, index=False)

    return merged["VIX"]
