from __future__ import annotations

from pathlib import Path

import pandas as pd

from . import config
from .exports import export_monitor_excel, write_alerts
from .panel import build_daily_panel
from .signals import add_signals, build_latest_summary
from .sources_binance import load_or_update_basis_history, load_or_update_funding_history, load_premium_snapshot


def run(symbols: list[str] | None = None) -> dict:
    root = Path(__file__).resolve().parents[3]
    raw_dir = root / config.RAW_DIRNAME
    reports_dir = root / config.REPORTS_DIRNAME
    raw_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    universe = symbols or list(config.DEFAULT_SYMBOLS)
    chunks: list[pd.DataFrame] = []

    for symbol in universe:
        funding = load_or_update_funding_history(symbol, raw_dir)
        basis = load_or_update_basis_history(symbol, raw_dir)
        snapshot = load_premium_snapshot(symbol, raw_dir)
        chunks.append(build_daily_panel(symbol, funding, basis, snapshot))

    panel = pd.concat(chunks, ignore_index=True) if chunks else pd.DataFrame()
    panel = add_signals(panel)
    summary = build_latest_summary(panel)

    monitor_path = export_monitor_excel(panel, summary, reports_dir)
    alerts_path = write_alerts(panel, summary, reports_dir)

    return {
        "panel": panel,
        "summary": summary,
        "monitor_path": monitor_path,
        "alerts_path": alerts_path,
    }


def main() -> None:
    out = run()
    print("Done")
    print(f"- Monitor: {out['monitor_path']}")
    print(f"- Alerts:  {out['alerts_path']}")


if __name__ == "__main__":
    main()

