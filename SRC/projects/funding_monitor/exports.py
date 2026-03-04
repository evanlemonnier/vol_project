from __future__ import annotations

from pathlib import Path

import pandas as pd
from openpyxl.utils import get_column_letter

from . import config


def _format_sheet(ws) -> None:
    ws.freeze_panes = "A2"
    header = {str(cell.value): cell.column for cell in ws[1] if cell.value}
    max_row = ws.max_row
    if max_row < 2:
        return

    date_col = header.get("date")
    if date_col:
        for r in range(2, max_row + 1):
            ws.cell(r, date_col).number_format = "yyyy-mm-dd"

    percent_cols = [header.get("funding_rate")]
    bps_cols = [header.get("basis_bps")]
    pct_rank_cols = [header.get("funding_pct"), header.get("basis_pct")]
    price_cols = [header.get("mark_price"), header.get("index_price")]

    for col in [c for c in percent_cols if c]:
        for r in range(2, max_row + 1):
            ws.cell(r, col).number_format = "0.0000%"
    for col in [c for c in bps_cols if c]:
        for r in range(2, max_row + 1):
            ws.cell(r, col).number_format = "0.00"
    for col in [c for c in pct_rank_cols if c]:
        for r in range(2, max_row + 1):
            ws.cell(r, col).number_format = "0.0"
    for col in [c for c in price_cols if c]:
        for r in range(2, max_row + 1):
            ws.cell(r, col).number_format = "0.00"

    for i in range(1, ws.max_column + 1):
        ws.column_dimensions[get_column_letter(i)].width = 14


def export_monitor_excel(panel: pd.DataFrame, summary: pd.DataFrame, reports_dir: Path) -> Path:
    reports_dir.mkdir(parents=True, exist_ok=True)
    out_path = reports_dir / config.OUT_MONITOR_XLSX

    signals = panel[panel["regime"] != "neutral"].tail(300).copy()

    top_long = panel.sort_values(["funding_pct", "basis_pct"], ascending=False).head(20).copy()
    top_short = panel.sort_values(["funding_pct", "basis_pct"], ascending=True).head(20).copy()
    top_long["event_type"] = "crowded_long"
    top_short["event_type"] = "crowded_short"
    events = pd.concat([top_long, top_short], ignore_index=True)

    with pd.ExcelWriter(out_path, engine="openpyxl") as writer:
        panel.to_excel(writer, index=False, sheet_name="daily")
        summary.to_excel(writer, index=False, sheet_name="summary")
        signals.to_excel(writer, index=False, sheet_name="signals")
        events.to_excel(writer, index=False, sheet_name="events")

        for ws in writer.book.worksheets:
            _format_sheet(ws)

    return out_path


def write_alerts(panel: pd.DataFrame, summary: pd.DataFrame, reports_dir: Path) -> Path:
    reports_dir.mkdir(parents=True, exist_ok=True)
    out_path = reports_dir / config.OUT_ALERTS_TXT

    lines = ["Funding & Basis Crowd Monitor", ""]
    if summary.empty:
        lines.append("No data available.")
    else:
        for _, row in summary.sort_values("symbol").iterrows():
            lines.append(
                f"{row['symbol']} | date={pd.to_datetime(row['date']).date()} | "
                f"funding={row['funding_rate'] * 100:.4f}% | basis={row['basis_bps']:.2f} bps | "
                f"funding_pct={row['funding_pct']:.1f} | basis_pct={row['basis_pct']:.1f} | regime={row['regime']}"
            )
        flags = summary[summary["regime"] != "neutral"]["symbol"].tolist()
        lines.extend(["", f"ALERT: {'YES' if flags else 'NO'}"])
        if flags:
            lines.append(f"Flagged symbols: {', '.join(flags)}")

    out_path.write_text("\n".join(lines), encoding="utf-8")
    return out_path

