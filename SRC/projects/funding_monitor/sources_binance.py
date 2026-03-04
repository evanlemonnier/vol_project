from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
import time

import pandas as pd
import requests

from . import config


def _utc_now_ms() -> int:
    return int(datetime.now(tz=timezone.utc).timestamp() * 1000)


def _to_ms(dt: datetime) -> int:
    return int(dt.timestamp() * 1000)


def _request_json(path: str, params: dict) -> list | dict:
    url = f"{config.BINANCE_FAPI_BASE}{path}"
    err: Exception | None = None
    for attempt in range(config.MAX_RETRIES):
        try:
            response = requests.get(url, params=params, timeout=config.REQUEST_TIMEOUT_SEC)
            response.raise_for_status()
            return response.json()
        except Exception as exc:  # pragma: no cover - network branch
            err = exc
            if attempt < config.MAX_RETRIES - 1:
                time.sleep(config.RETRY_BACKOFF_SEC * (attempt + 1))
    raise RuntimeError(f"Binance request failed for {path}: {err}")


def _cache_funding_path(raw_dir: Path, symbol: str) -> Path:
    return raw_dir / f"{symbol.lower()}_binance_funding.csv"


def _cache_basis_path(raw_dir: Path, symbol: str) -> Path:
    return raw_dir / f"{symbol.lower()}_binance_basis.csv"


def _cache_snapshot_path(raw_dir: Path, symbol: str) -> Path:
    return raw_dir / f"{symbol.lower()}_binance_premium_snapshot.csv"


def _read_csv_if_exists(path: Path) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path)


def _write_csv(path: Path, df: pd.DataFrame) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)


def _fetch_funding_pages(symbol: str, start_ms: int, end_ms: int) -> pd.DataFrame:
    rows: list[dict] = []
    cursor = start_ms

    while cursor <= end_ms:
        payload = _request_json(
            config.ENDPOINT_FUNDING,
            {
                "symbol": symbol,
                "startTime": cursor,
                "endTime": end_ms,
                "limit": config.PAGE_LIMIT,
            },
        )
        if not payload:
            break

        rows.extend(payload)
        last_ts = int(payload[-1]["fundingTime"])
        if last_ts >= end_ms or len(payload) < config.PAGE_LIMIT:
            break
        cursor = last_ts + 1

    if not rows:
        return pd.DataFrame(columns=["funding_time", "funding_rate", "symbol"])

    out = pd.DataFrame(rows)
    out["funding_time"] = pd.to_datetime(out["fundingTime"], unit="ms", utc=True).dt.tz_convert(None)
    out["funding_rate"] = pd.to_numeric(out["fundingRate"], errors="coerce")
    out["symbol"] = symbol
    out = out[["funding_time", "funding_rate", "symbol"]].dropna(subset=["funding_time", "funding_rate"])
    return out.sort_values("funding_time")


def _fetch_basis_klines(symbol: str, start_ms: int, end_ms: int) -> pd.DataFrame:
    rows: list[list] = []
    cursor = start_ms
    one_day_ms = 24 * 60 * 60 * 1000

    while cursor <= end_ms:
        payload = _request_json(
            config.ENDPOINT_PREMIUM_INDEX_KLINES,
            {
                "symbol": symbol,
                "interval": "1d",
                "startTime": cursor,
                "endTime": end_ms,
                "limit": config.PAGE_LIMIT,
            },
        )
        if not payload:
            break

        rows.extend(payload)
        last_open_time = int(payload[-1][0])
        if last_open_time >= end_ms or len(payload) < config.PAGE_LIMIT:
            break
        cursor = last_open_time + one_day_ms

    if not rows:
        return pd.DataFrame(columns=["date", "basis_bps", "symbol"])

    k = pd.DataFrame(rows)
    k["date"] = pd.to_datetime(k[0], unit="ms", utc=True).dt.tz_convert(None).dt.normalize()
    k["premium_close"] = pd.to_numeric(k[4], errors="coerce")
    k["basis_bps"] = k["premium_close"] * 10_000.0
    k["symbol"] = symbol
    out = k[["date", "basis_bps", "symbol"]].dropna(subset=["date", "basis_bps"])
    out = out.drop_duplicates(subset=["date"], keep="last").sort_values("date")
    return out


@dataclass
class PremiumSnapshot:
    symbol: str
    snapshot_time: datetime
    mark_price: float
    index_price: float
    basis_bps: float
    last_funding_rate: float | None


def load_premium_snapshot(symbol: str, raw_dir: Path) -> PremiumSnapshot:
    cache_path = _cache_snapshot_path(raw_dir, symbol)
    try:
        payload = _request_json(config.ENDPOINT_PREMIUM_INDEX, {"symbol": symbol})
        snap_time = pd.to_datetime(int(payload.get("time", _utc_now_ms())), unit="ms", utc=True).tz_convert(None)
        mark = float(payload["markPrice"])
        index = float(payload["indexPrice"])
        last_funding = payload.get("lastFundingRate")
        last_funding_rate = float(last_funding) if last_funding is not None else None
        basis = (mark / index - 1.0) * 10_000.0 if index else float("nan")
        snap = PremiumSnapshot(
            symbol=symbol,
            snapshot_time=snap_time,
            mark_price=mark,
            index_price=index,
            basis_bps=basis,
            last_funding_rate=last_funding_rate,
        )
        _write_csv(
            cache_path,
            pd.DataFrame(
                [
                    {
                        "symbol": symbol,
                        "snapshot_time": snap.snapshot_time,
                        "mark_price": snap.mark_price,
                        "index_price": snap.index_price,
                        "basis_bps": snap.basis_bps,
                        "last_funding_rate": snap.last_funding_rate,
                    }
                ]
            ),
        )
        return snap
    except Exception as exc:  # pragma: no cover - network branch
        cached = _read_csv_if_exists(cache_path)
        if cached.empty:
            raise RuntimeError(f"Unable to load premium snapshot for {symbol}: {exc}") from exc
        row = cached.iloc[-1]
        return PremiumSnapshot(
            symbol=symbol,
            snapshot_time=pd.to_datetime(row["snapshot_time"]),
            mark_price=float(row["mark_price"]),
            index_price=float(row["index_price"]),
            basis_bps=float(row["basis_bps"]),
            last_funding_rate=float(row["last_funding_rate"]) if pd.notna(row.get("last_funding_rate")) else None,
        )


def load_or_update_funding_history(symbol: str, raw_dir: Path) -> pd.DataFrame:
    cache_path = _cache_funding_path(raw_dir, symbol)
    old = _read_csv_if_exists(cache_path)
    end_ms = _utc_now_ms()

    if old.empty:
        start_dt = datetime.now(tz=timezone.utc) - timedelta(days=config.LOOKBACK_DAYS)
        start_ms = _to_ms(start_dt)
    else:
        old["funding_time"] = pd.to_datetime(old["funding_time"])
        last_dt = old["funding_time"].max().to_pydatetime().replace(tzinfo=timezone.utc)
        start_dt = last_dt - timedelta(days=config.CACHE_BACKFILL_DAYS)
        start_ms = _to_ms(start_dt)

    try:
        new = _fetch_funding_pages(symbol, start_ms, end_ms)
        merged = pd.concat([old, new], ignore_index=True)
        merged["funding_time"] = pd.to_datetime(merged["funding_time"])
        merged = merged.dropna(subset=["funding_time", "funding_rate"])
        merged = merged.drop_duplicates(subset=["funding_time"], keep="last").sort_values("funding_time")
        _write_csv(cache_path, merged)
        return merged
    except Exception as exc:  # pragma: no cover - network branch
        if old.empty:
            raise RuntimeError(f"Unable to fetch funding history for {symbol}: {exc}") from exc
        return old.sort_values("funding_time")


def load_or_update_basis_history(symbol: str, raw_dir: Path) -> pd.DataFrame:
    cache_path = _cache_basis_path(raw_dir, symbol)
    old = _read_csv_if_exists(cache_path)
    end_ms = _utc_now_ms()

    if old.empty:
        start_dt = datetime.now(tz=timezone.utc) - timedelta(days=config.LOOKBACK_DAYS)
        start_ms = _to_ms(start_dt)
    else:
        old["date"] = pd.to_datetime(old["date"]).dt.normalize()
        last_dt = old["date"].max().to_pydatetime().replace(tzinfo=timezone.utc)
        start_dt = last_dt - timedelta(days=config.CACHE_BACKFILL_DAYS)
        start_ms = _to_ms(start_dt)

    try:
        new = _fetch_basis_klines(symbol, start_ms, end_ms)
        merged = pd.concat([old, new], ignore_index=True)
        merged["date"] = pd.to_datetime(merged["date"]).dt.normalize()
        merged = merged.dropna(subset=["date", "basis_bps"])
        merged = merged.drop_duplicates(subset=["date"], keep="last").sort_values("date")
        _write_csv(cache_path, merged)
        return merged
    except Exception as exc:  # pragma: no cover - network branch
        if old.empty:
            raise RuntimeError(f"Unable to fetch basis history for {symbol}: {exc}") from exc
        return old.sort_values("date")

