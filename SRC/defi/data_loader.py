from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pandas as pd

from .constants import (
    COINGECKO_SUFFIX,
    COLUMN_SYNONYMS,
    DATASET_OPTIONAL,
    DATASET_REQUIRED,
    DEFILLAMA_SUFFIX,
    TREASURY_SUFFIX,
)


@dataclass
class DatasetStatus:
    name: str
    path: Path | None
    exists: bool
    last_modified: str | None = None
    missing_columns: list[str] = field(default_factory=list)
    dataframe: pd.DataFrame | None = None
    error: str | None = None


@dataclass
class ProtocolLoadResult:
    protocol: str
    defillama: DatasetStatus
    coingecko: DatasetStatus
    treasury: DatasetStatus
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def ready(self) -> bool:
        return (
            self.defillama.exists
            and self.coingecko.exists
            and not self.defillama.missing_columns
            and not self.coingecko.missing_columns
            and self.defillama.dataframe is not None
            and self.coingecko.dataframe is not None
        )


def discover_protocols(data_dir: Path) -> list[str]:
    if not data_dir.exists():
        return []

    protocols: set[str] = set()
    for suffix in (DEFILLAMA_SUFFIX, COINGECKO_SUFFIX, TREASURY_SUFFIX):
        for p in data_dir.glob(f"*{suffix}"):
            name = p.name[: -len(suffix)]
            if name:
                protocols.add(name)
    return sorted(protocols)


def _normalize_col(name: str) -> str:
    return name.strip().lower().replace(" ", "_")


def _timestamp(path: Path | None) -> str | None:
    if path is None or not path.exists():
        return None
    return pd.Timestamp(path.stat().st_mtime, unit="s").strftime("%Y-%m-%d %H:%M")


def _read_csv(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path.name}")
    return pd.read_csv(path)


def _map_columns(df: pd.DataFrame) -> dict[str, str]:
    normalized = {_normalize_col(c): c for c in df.columns}
    mapped: dict[str, str] = {}
    for canonical, aliases in COLUMN_SYNONYMS.items():
        for alias in aliases:
            if alias in normalized:
                mapped[canonical] = normalized[alias]
                break
    return mapped


def validate_dataset(df: pd.DataFrame, dataset: str) -> tuple[pd.DataFrame, list[str]]:
    if df.empty:
        return pd.DataFrame(), list(DATASET_REQUIRED[dataset])

    mapped = _map_columns(df)
    required = set(DATASET_REQUIRED[dataset])
    optional = set(DATASET_OPTIONAL[dataset])
    missing = sorted([c for c in required if c not in mapped])

    if missing:
        return pd.DataFrame(), missing

    target_cols = sorted(required | optional)
    selected: dict[str, Any] = {}
    for col in target_cols:
        if col in mapped:
            selected[col] = df[mapped[col]]
    out = pd.DataFrame(selected).copy()

    if "date" in out.columns:
        out["date"] = pd.to_datetime(out["date"], errors="coerce")
        out = out.dropna(subset=["date"])
    for col in out.columns:
        if col != "date":
            out[col] = pd.to_numeric(out[col], errors="coerce")

    out = out.dropna(how="all")
    out = out.sort_values("date") if "date" in out.columns else out
    out = out.drop_duplicates(subset=["date"], keep="last") if "date" in out.columns else out
    return out.reset_index(drop=True), []


def _load_one(dataset_name: str, path: Path | None) -> DatasetStatus:
    status = DatasetStatus(
        name=dataset_name,
        path=path,
        exists=bool(path and path.exists()),
        last_modified=_timestamp(path),
    )
    if not status.exists:
        return status

    assert path is not None
    try:
        raw = _read_csv(path)
        cleaned, missing = validate_dataset(raw, dataset_name)
        status.missing_columns = missing
        status.dataframe = cleaned if not missing else None
    except Exception as exc:  # pragma: no cover - defensive path
        status.error = str(exc)
    return status


def load_protocol_csvs(protocol: str, data_dir: Path) -> ProtocolLoadResult:
    defillama_path = data_dir / f"{protocol}{DEFILLAMA_SUFFIX}"
    coingecko_path = data_dir / f"{protocol}{COINGECKO_SUFFIX}"
    treasury_path = data_dir / f"{protocol}{TREASURY_SUFFIX}"

    result = ProtocolLoadResult(
        protocol=protocol,
        defillama=_load_one("defillama", defillama_path),
        coingecko=_load_one("coingecko", coingecko_path),
        treasury=_load_one("treasury", treasury_path),
    )

    for ds in (result.defillama, result.coingecko, result.treasury):
        if ds.error:
            result.errors.append(f"{ds.name}: {ds.error}")
        if ds.exists and ds.missing_columns:
            result.errors.append(f"{ds.name}: missing columns -> {', '.join(ds.missing_columns)}")

    if not result.treasury.exists:
        result.warnings.append("treasury file missing: will use manual treasury input")

    return result


def template_dataframe(dataset: str) -> pd.DataFrame:
    cols = list(DATASET_REQUIRED[dataset] + DATASET_OPTIONAL[dataset])
    seen: list[str] = []
    for c in cols:
        if c not in seen:
            seen.append(c)
    return pd.DataFrame(columns=seen)
