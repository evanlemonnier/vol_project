from __future__ import annotations

from pathlib import Path

import pandas as pd
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import PatternFill
from openpyxl.utils import get_column_letter

from .config import OUT_MONITOR_XLSX


# =============================================================================
# 6) EXPORTS (Excel)
# =============================================================================
def _get_header_map(ws) -> dict:
    header = {}
    for cell in ws[1]:
        if cell.value is not None:
            header[str(cell.value)] = cell.column
    return header


def _apply_formats(ws) -> None:
    ws.freeze_panes = "A2"
    header = _get_header_map(ws)

    date_col = header.get("Date")
    numeric_cols = [header.get(name) for name in ["VIX", "RV20", "VRP"] if header.get(name)]
    regime_col = header.get("regime")
    signal_col = header.get("vrp_signal")

    max_row = ws.max_row
    max_col = ws.max_column

    if date_col:
        for row in range(2, max_row + 1):
            ws.cell(row=row, column=date_col).number_format = "yyyy-mm-dd"

    for col in numeric_cols:
        for row in range(2, max_row + 1):
            ws.cell(row=row, column=col).number_format = "0.00"

    if max_row < 2:
        return

    last_col_letter = get_column_letter(max_col)

    if regime_col:
        regime_letter = get_column_letter(regime_col)
        row_range = f"A2:{last_col_letter}{max_row}"
        stress_fill = PatternFill(start_color="FFF4CCCC", end_color="FFF4CCCC", fill_type="solid")
        ws.conditional_formatting.add(
            row_range,
            FormulaRule(formula=[f"=${regime_letter}2=\"stress\""], fill=stress_fill),
        )

    if signal_col:
        signal_letter = get_column_letter(signal_col)
        signal_range = f"{signal_letter}2:{signal_letter}{max_row}"
        signal_fill = PatternFill(start_color="FFFFFF99", end_color="FFFFFF99", fill_type="solid")
        ws.conditional_formatting.add(
            signal_range,
            FormulaRule(
                formula=[f"=OR(${signal_letter}2=\"cheap_protection\",${signal_letter}2=\"expensive_protection\")"],
                fill=signal_fill,
            ),
        )


def export_monitor_excel(df: pd.DataFrame, summary: dict, reports_dir: Path) -> Path:
    """
    Exporte un fichier Excel 'monitor.xlsx' dans `reports/`.
    Onglets:
      - daily : panel complet
      - summary : KPIs
      - signals : derniers signaux non neutral
      - events : top cheap/expensive (top 10)
    """
    out_path = reports_dir / OUT_MONITOR_XLSX

    daily = df.reset_index().rename(columns={df.reset_index().columns[0]: "Date"}).copy()
    for col in ["SPY_Close", "VIX", "RV20", "VRP"]:
        if col in daily.columns:
            daily[col] = pd.to_numeric(daily[col], errors="coerce")

    signals = daily[daily.get("vrp_signal") != "neutral"].tail(200).copy()

    top_expensive = df.sort_values("VRP", ascending=False).head(10).reset_index()
    top_cheap = df.sort_values("VRP", ascending=True).head(10).reset_index()
    top_expensive.rename(columns={top_expensive.columns[0]: "Date"}, inplace=True)
    top_cheap.rename(columns={top_cheap.columns[0]: "Date"}, inplace=True)

    events = pd.concat(
        [
            top_expensive.assign(event_type="expensive_protection"),
            top_cheap.assign(event_type="cheap_protection"),
        ],
        axis=0,
        ignore_index=True,
    )

    summary_df = pd.DataFrame(list(summary.items()), columns=["metric", "value"])

    with pd.ExcelWriter(out_path, engine="openpyxl") as writer:
        daily.to_excel(writer, index=False, sheet_name="daily")
        summary_df.to_excel(writer, index=False, sheet_name="summary")
        signals.to_excel(writer, index=False, sheet_name="signals")
        events.to_excel(writer, index=False, sheet_name="events")

        for sheet in writer.book.worksheets:
            _apply_formats(sheet)

    return out_path
