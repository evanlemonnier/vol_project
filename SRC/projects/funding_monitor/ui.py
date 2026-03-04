from __future__ import annotations

from pathlib import Path
import sys

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

root = Path(__file__).resolve().parents[3]
src_path = root / "src"
if str(src_path) not in sys.path:
    sys.path.insert(0, str(src_path))

from app.components import page_header, section  # noqa: E402
from projects.funding_monitor import config  # noqa: E402
from projects.funding_monitor.cli import run as run_monitor  # noqa: E402


@st.cache_data(show_spinner=False)
def _refresh_and_load(symbols: tuple[str, ...]) -> dict:
    return run_monitor(list(symbols))


def _fmt_regime(value: str) -> str:
    return value.replace("_", " ").title()


def render_funding_monitor(t: dict) -> None:
    page_header(t["funding_title"], t["funding_caption"], t.get("funding_tags"))
    guide = section(t["funding_guide_title"])
    with guide:
        st.write(t["funding_guide_body"])

    cfg = section(t["funding_universe"])
    with cfg:
        selected = st.multiselect(
            t["funding_select_symbols"],
            options=list(config.DEFAULT_SYMBOLS),
            default=list(config.DEFAULT_SYMBOLS),
        )
        if not selected:
            st.warning(t["funding_select_warning"])
            return

    with st.spinner(t["refreshing"]):
        data = _refresh_and_load(tuple(selected))

    panel = data["panel"]
    summary = data["summary"]
    if panel.empty or summary.empty:
        st.warning(t["no_data"])
        return

    st.caption(
        f"{t['latest_date']} {pd.to_datetime(summary['date']).max().strftime('%Y-%m-%d')} | "
        f"{t['funding_outputs']}: {data['monitor_path'].name}, {data['alerts_path'].name}"
    )

    snap = section(t["snapshot_title"])
    with snap:
        cols = st.columns(len(summary))
        for col, row in zip(cols, summary.sort_values("symbol").itertuples(index=False)):
            with col:
                box = st.container(border=True)
                with box:
                    st.markdown(f"**{row.symbol}**")
                    st.metric(t["funding_kpi_funding"], f"{row.funding_rate * 100:.4f}%")
                    st.metric(t["funding_kpi_basis"], f"{row.basis_bps:.2f} bps")
                    st.caption(f"{t['regime']}: {_fmt_regime(row.regime)}")
                    st.caption(f"{t['percentile']}: F {row.funding_pct:.1f} | B {row.basis_pct:.1f}")

    chart_cfg = section(t["charts_title"])
    with chart_cfg:
        symbol = st.selectbox(t["funding_chart_symbol"], options=sorted(summary["symbol"].unique()))
        df = panel[panel["symbol"] == symbol].copy().sort_values("date")
        if df.empty:
            st.warning(t["no_data"])
            return

        f_p10 = df["funding_rate"].quantile(config.FUNDING_QUANTILE_LOW)
        f_p90 = df["funding_rate"].quantile(config.FUNDING_QUANTILE_HIGH)
        b_p10 = df["basis_bps"].quantile(config.BASIS_QUANTILE_LOW)
        b_p90 = df["basis_bps"].quantile(config.BASIS_QUANTILE_HIGH)

        f_fig = go.Figure()
        f_fig.add_trace(
            go.Scatter(
                x=df["date"],
                y=df["funding_rate"] * 100.0,
                mode="lines",
                name=t["funding_kpi_funding"],
            )
        )
        f_fig.add_hline(y=f_p10 * 100.0, line_dash="dot", line_color="orange", annotation_text="P10")
        f_fig.add_hline(y=f_p90 * 100.0, line_dash="dot", line_color="red", annotation_text="P90")
        f_fig.update_layout(title=t["funding_chart_funding"], yaxis_title="%")
        st.plotly_chart(f_fig, width="stretch")

        b_fig = go.Figure()
        b_fig.add_trace(
            go.Scatter(
                x=df["date"],
                y=df["basis_bps"],
                mode="lines",
                name=t["funding_kpi_basis"],
            )
        )
        b_fig.add_hline(y=b_p10, line_dash="dot", line_color="orange", annotation_text="P10")
        b_fig.add_hline(y=b_p90, line_dash="dot", line_color="red", annotation_text="P90")
        b_fig.update_layout(title=t["funding_chart_basis"], yaxis_title="bps")
        st.plotly_chart(b_fig, width="stretch")

    signals = section(t["recent_signals"])
    with signals:
        recent = panel[panel["regime"] != "neutral"].copy().sort_values("date").tail(30)
        if recent.empty:
            st.info(t["signal_neutral"])
        else:
            recent["date"] = pd.to_datetime(recent["date"]).dt.strftime("%Y-%m-%d")
            show = recent[
                ["date", "symbol", "funding_rate", "basis_bps", "funding_pct", "basis_pct", "regime"]
            ].rename(
                columns={
                    "date": t["col_date"],
                    "symbol": t["col_symbol"],
                    "funding_rate": t["col_funding"],
                    "basis_bps": t["col_basis"],
                    "funding_pct": t["col_funding_pct"],
                    "basis_pct": t["col_basis_pct"],
                    "regime": t["col_regime"],
                }
            )
            st.dataframe(
                show.style.format(
                    {
                        t["col_funding"]: "{:.4%}",
                        t["col_basis"]: "{:.2f}",
                        t["col_funding_pct"]: "{:.1f}",
                        t["col_basis_pct"]: "{:.1f}",
                    }
                ),
                width="stretch",
                height=320,
            )

