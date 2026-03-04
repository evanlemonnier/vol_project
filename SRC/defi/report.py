from __future__ import annotations

from pathlib import Path
import tempfile

from fpdf import FPDF
import matplotlib.pyplot as plt
import pandas as pd


def _line_chart(df: pd.DataFrame, y_cols: list[str], title: str, out_path: Path) -> None:
    fig, ax = plt.subplots(figsize=(8, 3.2))
    for col in y_cols:
        if col in df.columns:
            ax.plot(df["date"], df[col], label=col)
    ax.set_title(title)
    ax.grid(alpha=0.2)
    ax.legend(loc="upper left")
    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)


def _scenario_chart(scenario_table: pd.DataFrame, out_path: Path) -> None:
    fig, ax = plt.subplots(figsize=(8, 3.2))
    if not scenario_table.empty and "Scenario" in scenario_table.columns and "MC/Rev" in scenario_table.columns:
        ax.bar(scenario_table["Scenario"], scenario_table["MC/Rev"], color=["#bfdbfe", "#60a5fa", "#2563eb"])
    ax.set_title("Scenario MC/Rev")
    ax.grid(alpha=0.2, axis="y")
    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)


def _fmt_usd(value: float) -> str:
    if pd.isna(value):
        return "n/a"
    return f"${value:,.0f}"


def _fmt_num(value: float) -> str:
    if pd.isna(value):
        return "n/a"
    return f"{value:,.2f}"


def build_investment_memo_pdf(
    protocol: str,
    mart: pd.DataFrame,
    snapshot: dict[str, float | str],
    scenario_table: pd.DataFrame,
) -> bytes:
    with tempfile.TemporaryDirectory() as td:
        temp = Path(td)
        p1_chart = temp / "snapshot.png"
        p2_chart = temp / "sustainability.png"
        p3_chart = temp / "valuation.png"

        _line_chart(
            mart,
            ["monthly_revenue_usd", "monthly_fees_usd"],
            "Revenue and Fees",
            p1_chart,
        )
        _line_chart(
            mart,
            ["runway_months", "revenue_tvl_ratio"],
            "Runway and Revenue/TVL",
            p2_chart,
        )
        _scenario_chart(scenario_table, p3_chart)

        pdf = FPDF(format="A4")
        pdf.set_auto_page_break(auto=True, margin=12)

        # Page 1
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 16)
        pdf.cell(0, 10, f"Investment Memo - {protocol}", ln=1)
        pdf.set_font("Helvetica", size=10)
        pdf.multi_cell(
            0,
            5,
            "Business snapshot from manually imported DeFi data "
            "(DefiLlama/CoinGecko CSV exports).",
        )
        pdf.ln(1)
        pdf.multi_cell(
            0,
            5,
            f"Monthly Revenue: {_fmt_usd(float(snapshot.get('monthly_revenue_usd', float('nan'))))}\n"
            f"Annualized Revenue: {_fmt_usd(float(snapshot.get('annualized_revenue_usd', float('nan'))))}\n"
            f"MC/Rev: {_fmt_num(float(snapshot.get('mc_rev_multiple', float('nan'))))}x",
        )
        pdf.image(str(p1_chart), x=10, y=70, w=190)

        # Page 2
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, "Sustainability", ln=1)
        pdf.set_font("Helvetica", size=10)
        pdf.multi_cell(
            0,
            5,
            f"Treasury: {_fmt_usd(float(snapshot.get('treasury_usd', float('nan'))))}\n"
            f"Burn: {_fmt_usd(float(snapshot.get('burn_usd', float('nan'))))} per month\n"
            f"Runway: {_fmt_num(float(snapshot.get('runway_months', float('nan'))))} months",
        )
        pdf.image(str(p2_chart), x=10, y=55, w=190)
        pdf.ln(100)
        pdf.multi_cell(
            0,
            5,
            "Stress test note: runway and valuation are scenario-sensitive. "
            "Use conservative assumptions for downside planning.",
        )

        # Page 3
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, "Valuation and Risks", ln=1)
        pdf.set_font("Helvetica", size=10)
        pdf.multi_cell(
            0,
            5,
            "Valuation uses market cap divided by annualized revenue. "
            "Outputs are directional and depend on data quality and market regime.",
        )
        pdf.image(str(p3_chart), x=10, y=45, w=190)
        pdf.ln(100)
        pdf.multi_cell(
            0,
            5,
            "Key risks:\n"
            "1) Revenue cyclicality and token incentives.\n"
            "2) TVL sensitivity to market beta.\n"
            "3) Manual data refresh lag (no live API).",
        )

        return bytes(pdf.output(dest="S"))
