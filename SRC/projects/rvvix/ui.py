from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path
import sys

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

root = Path(__file__).resolve().parents[3]
src_path = root / "src"
if str(src_path) not in sys.path:
    sys.path.insert(0, str(src_path))

from app.components import kpi_cards, page_header, section  # noqa: E402
from projects.rvvix import config  # noqa: E402
from projects.rvvix.alerts import write_alerts  # noqa: E402
from projects.rvvix.exports_excel import export_monitor_excel  # noqa: E402
from projects.rvvix.panel import add_regimes_and_signals, build_panel  # noqa: E402
from projects.rvvix.sources import load_or_update_cached_stooq, load_or_update_cached_vix  # noqa: E402
from projects.rvvix.summary import build_summary  # noqa: E402


def _so_what_message(latest_regime: str, latest_signal: str, t: dict) -> str:
    if latest_regime == "stress" and latest_signal != "neutral":
        return t["so_what_stress_signal"]
    if latest_regime == "stress":
        return t["so_what_stress"]
    if latest_signal == "cheap_protection":
        return t["so_what_cheap"]
    if latest_signal == "expensive_protection":
        return t["so_what_expensive"]
    return t["so_what_normal"]


def _map_regime(value: str, t: dict) -> str:
    if value == "stress":
        return t["regime_stress"]
    return t["regime_normal"]


def _map_signal(value: str, t: dict) -> str:
    if value == "cheap_protection":
        return t["signal_cheap"]
    if value == "expensive_protection":
        return t["signal_expensive"]
    return t["signal_neutral"]


@st.cache_data(show_spinner=False)
def _refresh_and_load() -> dict:
    raw_dir = root / config.RAW_DIRNAME
    processed_dir = root / "data" / "processed"
    reports_dir = root / "reports"
    processed_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    spy = load_or_update_cached_stooq(config.STOOQ_SYMBOL_SPY, raw_dir)
    vix = load_or_update_cached_vix(raw_dir)

    df = build_panel(spy, vix)
    df, vix_p80, vrp_p10, vrp_p90 = add_regimes_and_signals(df)
    df.index.name = "Date"

    summary = build_summary(df, vix_p80, vrp_p10, vrp_p90, recent_days=config.RECENT_DAYS)

    out_csv = processed_dir / config.OUT_RESULTS_CSV
    df.to_csv(out_csv, index=True)

    out_monitor = export_monitor_excel(df, summary, reports_dir)
    out_alerts = None
    if config.EXPORT_ALERTS:
        out_alerts = write_alerts(df, reports_dir)

    df_csv = pd.read_csv(out_csv, parse_dates=["Date"]).set_index("Date")

    return {
        "df": df_csv,
        "summary": summary,
        "vix_p80": vix_p80,
        "vrp_p10": vrp_p10,
        "vrp_p90": vrp_p90,
        "out_csv": out_csv,
        "out_monitor": out_monitor,
        "out_alerts": out_alerts,
        "updated_at": datetime.now(),
    }


def render_rvvix(t: dict) -> None:
    page_header(t["rvvix_title"], t["rvvix_caption"], t.get("rvvix_tags"))
    guide = section(t.get("rvvix_guide_title", "Quick guide"))
    with guide:
        st.write(t.get("rvvix_guide_body", ""))

    with st.spinner(t["refreshing"]):
        data = _refresh_and_load()

    df = data["df"]
    summary = data["summary"]
    vrp_p10 = data["vrp_p10"]
    vrp_p90 = data["vrp_p90"]

    st.caption(
        f"{t['updated_at']} {data['updated_at'].strftime('%Y-%m-%d %H:%M')} | "
        f"{t['latest_date']} {summary['latest_date']}"
    )

    min_date = df.index.min().date()
    max_date = df.index.max().date()
    range_choice = st.radio(
        t["range_label"],
        [t["range_3m"], t["range_1y"], t["range_all"]],
        index=1,
        horizontal=True,
    )
    if range_choice == t["range_3m"]:
        start = max_date - timedelta(days=90)
    elif range_choice == t["range_1y"]:
        start = max_date - timedelta(days=365)
    else:
        start = min_date

    if start < min_date:
        start = min_date

    df_view = df.loc[pd.to_datetime(start) : pd.to_datetime(max_date)]
    if df_view.empty:
        st.warning(t["no_data"])
        return

    regime_display = _map_regime(summary["latest_regime"], t)
    signal_display = _map_signal(summary["latest_signal"], t)

    def _pct_or_none(value: float) -> str | None:
        return f"{t['percentile']} {value:.0f}" if pd.notna(value) else None

    snapshot = section(t["snapshot_title"])
    with snapshot:
        kpi_cards(
            [
                (t["label_vix"], f"{summary['latest_vix']:.2f}", _pct_or_none(summary["vix_percentile"])),
                (t["label_rv20"], f"{summary['latest_rv20']:.2f}", None),
                (t["label_vrp"], f"{summary['latest_vrp']:.2f}", _pct_or_none(summary["vrp_percentile"])),
                (t["regime"], regime_display, None),
                (t["signal"], signal_display, None),
            ]
        )

    so_what = _so_what_message(summary["latest_regime"], summary["latest_signal"], t)
    so_what_block = section(t["so_what_title"])
    with so_what_block:
        if summary["latest_regime"] == "stress":
            st.warning(so_what)
        else:
            st.info(so_what)

    charts = section(t["charts_title"])
    col_left, col_right = charts.columns(2, gap="large")

    df_plot = df_view.rename(columns={"VIX": t["label_vix"], "RV20": t["label_rv20"]}).reset_index()
    fig_rv_vix = px.line(
        df_plot,
        x="Date",
        y=[t["label_vix"], t["label_rv20"]],
        title=t["vix_vs_rv20"],
        labels={"value": t["vol_pct"], "variable": t["series"]},
    )
    fig_rv_vix.update_layout(legend_title_text="", height=360)
    col_left.plotly_chart(fig_rv_vix, width="stretch")

    fig_vrp = go.Figure()
    fig_vrp.add_trace(go.Scatter(x=df_view.index, y=df_view["VRP"], mode="lines", name=t["label_vrp"]))
    fig_vrp.add_trace(
        go.Scatter(
            x=[df.index.max()],
            y=[summary["latest_vrp"]],
            mode="markers",
            marker=dict(size=8, color="black"),
            name=t["today_marker"],
        )
    )
    fig_vrp.add_hline(y=vrp_p10, line_dash="dot", line_color="green", annotation_text=t["vrp_p10"])
    fig_vrp.add_hline(y=vrp_p90, line_dash="dot", line_color="red", annotation_text=t["vrp_p90"])
    fig_vrp.update_layout(title=t["vrp_with_lines"], height=360, yaxis_title=t["vol_points"])
    col_right.plotly_chart(fig_vrp, width="stretch")

    tables = section(t["tables_title"])
    with tables:
        recent = df[df["vrp_signal"] != "neutral"].tail(30).copy()
        recent = recent.reset_index().rename(columns={"index": "Date"})
        recent["Date"] = pd.to_datetime(recent["Date"]).dt.strftime("%Y-%m-%d")
        recent["Regime"] = recent["regime"].map(lambda v: _map_regime(v, t))
        recent["Signal"] = recent["vrp_signal"].map(lambda v: _map_signal(v, t))
        recent = recent[["Date", "VIX", "RV20", "VRP", "Regime", "Signal"]].rename(
            columns={
                "Date": t["col_date"],
                "VIX": t["col_vix"],
                "RV20": t["col_rv20"],
                "VRP": t["col_vrp"],
                "Regime": t["col_regime"],
                "Signal": t["col_signal"],
            }
        )

        top_expensive = df.sort_values("VRP", ascending=False).head(10).copy()
        top_cheap = df.sort_values("VRP", ascending=True).head(10).copy()
        top_expensive = top_expensive.reset_index().rename(columns={"index": "Date"})
        top_cheap = top_cheap.reset_index().rename(columns={"index": "Date"})
        top_expensive["Date"] = pd.to_datetime(top_expensive["Date"]).dt.strftime("%Y-%m-%d")
        top_cheap["Date"] = pd.to_datetime(top_cheap["Date"]).dt.strftime("%Y-%m-%d")
        top_expensive["Regime"] = top_expensive["regime"].map(lambda v: _map_regime(v, t))
        top_expensive["Signal"] = top_expensive["vrp_signal"].map(lambda v: _map_signal(v, t))
        top_cheap["Regime"] = top_cheap["regime"].map(lambda v: _map_regime(v, t))
        top_cheap["Signal"] = top_cheap["vrp_signal"].map(lambda v: _map_signal(v, t))
        top_expensive = top_expensive[["Date", "VIX", "RV20", "VRP", "Regime", "Signal"]].rename(
            columns={
                "Date": t["col_date"],
                "VIX": t["col_vix"],
                "RV20": t["col_rv20"],
                "VRP": t["col_vrp"],
                "Regime": t["col_regime"],
                "Signal": t["col_signal"],
            }
        )
        top_cheap = top_cheap[["Date", "VIX", "RV20", "VRP", "Regime", "Signal"]].rename(
            columns={
                "Date": t["col_date"],
                "VIX": t["col_vix"],
                "RV20": t["col_rv20"],
                "VRP": t["col_vrp"],
                "Regime": t["col_regime"],
                "Signal": t["col_signal"],
            }
        )

        def _style_table(df_in: pd.DataFrame) -> pd.io.formats.style.Styler:
            def _signal_style(val: str) -> str:
                if val == t["signal_cheap"]:
                    return "background-color: #0E2A21; color: #C7F9E9;"
                if val == t["signal_expensive"]:
                    return "background-color: #34131A; color: #FFD6DD;"
                return ""

            def _regime_style(val: str) -> str:
                if val == t["regime_stress"]:
                    return "background-color: #2A1E08; color: #FFE7A8;"
                return ""

            return (
                df_in.style.format(
                    {t["col_vix"]: "{:.2f}", t["col_rv20"]: "{:.2f}", t["col_vrp"]: "{:.2f}"}
                )
                .set_properties(**{"color": "#E6EEFF"})
                .map(_signal_style, subset=[t["col_signal"]])
                .map(_regime_style, subset=[t["col_regime"]])
            )

        st.subheader(t["recent_signals"])
        st.dataframe(_style_table(recent), width="stretch", height=280)

        st.subheader(t["extremes_title"])
        left, right = st.columns(2, gap="large")
        left.write(t["top10_expensive"])
        left.dataframe(_style_table(top_expensive), width="stretch", height=240)
        right.write(t["top10_cheap"])
        right.dataframe(_style_table(top_cheap), width="stretch", height=240)

    st.download_button(
        t["download_csv"],
        data=df.to_csv(index=True),
        file_name=config.OUT_RESULTS_CSV,
        mime="text/csv",
    )
