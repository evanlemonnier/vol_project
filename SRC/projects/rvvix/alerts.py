from __future__ import annotations

from pathlib import Path

import pandas as pd

from .config import OUT_ALERTS_TXT
def _write_text(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8")


# =============================================================================
# 7) ALERTS
# =============================================================================
def write_alerts(df: pd.DataFrame, reports_dir: Path) -> Path:
    """
    Write alerts.txt (overwritten on each run).
    """
    if df.empty:
        raise ValueError("write_alerts() received an empty dataframe.")

    out_path = reports_dir / OUT_ALERTS_TXT
    last = df.iloc[-1]

    lines = [
        f"date: {df.index.max().date()}",
        f"VIX: {last['VIX']:.2f} | RV20: {last['RV20']:.2f} | VRP: {last['VRP']:.2f}",
        f"regime: {last['regime']} | vrp_signal: {last['vrp_signal']}",
    ]

    is_alert = (last["regime"] == "stress") or (last["vrp_signal"] != "neutral")
    lines.append(f"ALERT: {'YES' if is_alert else 'NO'}")

    _write_text(out_path, "\n".join(lines))
    return out_path
