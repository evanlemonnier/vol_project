from __future__ import annotations

from pathlib import Path
import sys

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

root = Path(__file__).resolve().parents[2]
src_path = root / "src"
if str(src_path) not in sys.path:
    sys.path.insert(0, str(src_path))

from app.components import kpi_cards, page_header, section  # noqa: E402
from defi.constants import BurnMode, PRESET_SCENARIOS  # noqa: E402
from defi.data_loader import discover_protocols, load_protocol_csvs, template_dataframe  # noqa: E402
from defi.kpis import compute_kpis  # noqa: E402
from defi.report import build_investment_memo_pdf  # noqa: E402
from defi.scenario import apply_scenario  # noqa: E402
from defi.transform import build_data_mart  # noqa: E402


def _fmt_usd(x: float) -> str:
    if pd.isna(x):
        return "n/a"
    return f"${x:,.0f}"


def _fmt_pct(x: float) -> str:
    if pd.isna(x):
        return "n/a"
    return f"{x:.1f}%"


def _fmt_num(x: float) -> str:
    if pd.isna(x):
        return "n/a"
    if x == float("inf"):
        return "inf"
    return f"{x:,.2f}"


def _guide_content(lang: str) -> tuple[str, str]:
    if lang == "fr":
        return (
            "Mode d'emploi",
            (
                "A quoi sert l'outil: analyser rapidement la traction, la soutenabilite et la valorisation "
                "d'un protocole DeFi a partir de CSV locaux.\n\n"
                "Comment l'utiliser: deposer les fichiers dans `data/`, choisir le protocole, verifier le statut "
                "des colonnes puis lire Overview, Sustainability et Valuation.\n\n"
                "Comment lire les donnees: comparer MC/Rev, runway et tendances revenus/TVL pour juger la qualite "
                "et le risque."
            ),
        )
    return (
        "How to use",
        (
            "What it does: quickly evaluates traction, sustainability, and valuation for a DeFi protocol from "
            "local CSV files.\n\n"
            "How to use: place files in `data/`, select protocol, validate column status, then review Overview, "
            "Sustainability, and Valuation tabs.\n\n"
            "How to read: compare MC/Rev, runway, and revenue/TVL trends to assess quality and risk."
        ),
    )


@st.cache_data(show_spinner=False)
def _cached_load(protocol: str, data_dir_str: str):
    return load_protocol_csvs(protocol, Path(data_dir_str))


def _template_downloads() -> None:
    with st.expander("Template download"):
        for dataset in ("defillama", "coingecko", "treasury"):
            sample = template_dataframe(dataset).to_csv(index=False).encode("utf-8")
            st.download_button(
                label=f"Download {dataset} template",
                data=sample,
                file_name=f"sample_{dataset}.csv",
                mime="text/csv",
                width="stretch",
            )


def _checklist(result) -> None:
    def _ok(ds) -> bool:
        return ds.exists and not ds.missing_columns and ds.error is None

    rows = [
        ("DefiLlama", _ok(result.defillama)),
        ("CoinGecko", _ok(result.coingecko)),
        ("Treasury", result.treasury.exists and result.treasury.error is None),
    ]
    marks = [f"{name}: {'OK' if ok else 'MISSING'}" for name, ok in rows]
    st.caption(" | ".join(marks))


def _last_update_caption(result) -> str:
    stamps = []
    for ds in (result.defillama, result.coingecko, result.treasury):
        if ds.last_modified:
            stamps.append(f"{ds.name}: {ds.last_modified}")
    return " | ".join(stamps) if stamps else "No files detected."


def _scenario_controls(prefix: str = "defi"):
    c1, c2, c3 = st.columns(3)
    if c1.button("Bear", key=f"{prefix}_preset_bear"):
        for k, v in PRESET_SCENARIOS["bear"].items():
            st.session_state[f"{prefix}_{k}"] = float(v)
        st.rerun()
    if c2.button("Base", key=f"{prefix}_preset_base"):
        for k, v in PRESET_SCENARIOS["base"].items():
            st.session_state[f"{prefix}_{k}"] = float(v)
        st.rerun()
    if c3.button("Bull", key=f"{prefix}_preset_bull"):
        for k, v in PRESET_SCENARIOS["bull"].items():
            st.session_state[f"{prefix}_{k}"] = float(v)
        st.rerun()

    revenue_shock = st.slider(
        "Revenue shock (%)",
        min_value=-80,
        max_value=80,
        value=int(st.session_state.get(f"{prefix}_revenue_shock_pct", 0)),
        key=f"{prefix}_revenue_shock_pct",
    )
    tvl_shock = st.slider(
        "TVL shock (%)",
        min_value=-80,
        max_value=80,
        value=int(st.session_state.get(f"{prefix}_tvl_shock_pct", 0)),
        key=f"{prefix}_tvl_shock_pct",
    )
    mcap_shock = st.slider(
        "Market cap shock (%)",
        min_value=-80,
        max_value=80,
        value=int(st.session_state.get(f"{prefix}_market_cap_shock_pct", 0)),
        key=f"{prefix}_market_cap_shock_pct",
    )
    burn_shock = st.slider(
        "Burn adjustment (%)",
        min_value=-80,
        max_value=80,
        value=int(st.session_state.get(f"{prefix}_burn_adjustment_pct", 0)),
        key=f"{prefix}_burn_adjustment_pct",
    )
    return float(revenue_shock), float(tvl_shock), float(mcap_shock), float(burn_shock)


def _seed_from_protocol(protocol: str) -> int:
    return sum(ord(c) for c in protocol) % 100_000


def _create_demo_csvs(protocol: str, data_dir: Path) -> None:
    data_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(_seed_from_protocol(protocol))
    dates = pd.date_range(end=pd.Timestamp.today().normalize(), periods=540, freq="D")

    base_rev = 450_000 + np.linspace(0, 180_000, len(dates))
    seasonality = 1.0 + 0.18 * np.sin(np.linspace(0, 16 * np.pi, len(dates)))
    noise = rng.normal(0, 45_000, len(dates))
    revenue = np.maximum(20_000, base_rev * seasonality + noise)
    fees = revenue * (1.55 + rng.normal(0, 0.08, len(dates)))
    tvl = np.maximum(50_000_000, 900_000_000 + np.linspace(0, 350_000_000, len(dates)) + rng.normal(0, 30_000_000, len(dates)))

    defillama = pd.DataFrame(
        {
            "date": dates.strftime("%Y-%m-%d"),
            "fees_usd": fees.round(2),
            "revenue_usd": revenue.round(2),
            "tvl_usd": tvl.round(2),
        }
    )
    defillama.to_csv(data_dir / f"{protocol}_defillama.csv", index=False)

    price = np.maximum(0.2, 2.5 + np.cumsum(rng.normal(0, 0.04, len(dates))))
    market_cap = np.maximum(80_000_000, price * 260_000_000 + rng.normal(0, 25_000_000, len(dates)))
    volume = np.maximum(1_000_000, market_cap * (0.05 + rng.normal(0, 0.01, len(dates))))
    coingecko = pd.DataFrame(
        {
            "date": dates.strftime("%Y-%m-%d"),
            "price_usd": price.round(4),
            "market_cap_usd": market_cap.round(2),
            "volume_usd": volume.round(2),
        }
    )
    coingecko.to_csv(data_dir / f"{protocol}_coingecko.csv", index=False)

    treasury = pd.DataFrame(
        {
            "date": [dates[-1].strftime("%Y-%m-%d")],
            "treasury_usd": [120_000_000.0],
        }
    )
    treasury.to_csv(data_dir / f"{protocol}_treasury.csv", index=False)


def render_defi_analyzer_page() -> None:
    page_header(
        "DeFi Protocol Financial Analyzer",
        "Data source: manually imported CSV exports (DefiLlama/CoinGecko).",
        badge="DEFI ANALYZER",
    )
    lang = st.session_state.get("lang", "fr")
    guide_title, guide_body = _guide_content(lang)
    guide = section(guide_title)
    with guide:
        st.write(guide_body)

    data_dir = root / "data"
    protocols = discover_protocols(data_dir)

    with st.sidebar:
        st.subheader("Data Manager")
        if protocols:
            protocol = st.selectbox("Protocol", protocols, index=0)
        else:
            protocol = st.text_input("Protocol", value="uniswap")
        st.caption(f"Folder: {data_dir}")
        _template_downloads()

    if not protocol:
        st.warning("Select a protocol to continue.")
        return

    result = _cached_load(protocol, str(data_dir))

    info = section("Data status")
    with info:
        st.write(_last_update_caption(result))
        _checklist(result)
        for err in result.errors:
            st.error(err)
        for warning in result.warnings:
            st.warning(warning)
        if result.defillama.missing_columns:
            st.caption(f"DefiLlama missing: {', '.join(result.defillama.missing_columns)}")
        if result.coingecko.missing_columns:
            st.caption(f"CoinGecko missing: {', '.join(result.coingecko.missing_columns)}")

    if not result.ready:
        onboarding = section("How to start")
        with onboarding:
            st.info("Load valid DefiLlama and CoinGecko files to compute analytics.")
            st.write(
                "Expected files:\n"
                f"- `{data_dir}/{protocol}_defillama.csv`\n"
                f"- `{data_dir}/{protocol}_coingecko.csv`\n"
                f"- optional: `{data_dir}/{protocol}_treasury.csv`"
            )
            st.caption("Use the template downloads in the sidebar if needed.")
            if st.button("Create demo CSV files", key=f"demo_seed_{protocol}", width="content"):
                _create_demo_csvs(protocol, data_dir)
                st.cache_data.clear()
                st.rerun()
        return

    treasury_manual = st.sidebar.number_input("Manual treasury (USD)", min_value=0.0, value=0.0, step=1000.0)

    mart = build_data_mart(
        result.defillama.dataframe,  # type: ignore[arg-type]
        result.coingecko.dataframe,  # type: ignore[arg-type]
        result.treasury.dataframe,
    )
    if mart.empty:
        st.warning("No data available after monthly aggregation.")
        return

    burn_mode = st.radio("Burn proxy", [BurnMode.FIXED, BurnMode.PCT_REVENUE], horizontal=True)
    burn_fixed = st.number_input("Fixed burn (USD/month)", min_value=0.0, value=0.0, step=1000.0)
    burn_rate = st.slider("Burn rate (% of revenue)", min_value=0, max_value=200, value=40)

    mart_kpi, snap = compute_kpis(
        mart,
        treasury_manual_usd=float(treasury_manual),
        burn_mode=burn_mode,
        burn_fixed_usd=float(burn_fixed),
        burn_rate_pct=float(burn_rate),
    )
    if not snap:
        st.warning("Unable to compute KPIs.")
        return

    scenario = section("Scenario Engine")
    with scenario:
        revenue_shock, tvl_shock, mcap_shock, burn_adj = _scenario_controls()
        stressed = apply_scenario(
            base_revenue_usd=float(snap["monthly_revenue_usd"]),
            base_tvl_usd=float(snap["tvl_usd"]),
            base_market_cap_usd=float(snap["market_cap_usd"]),
            base_burn_usd=float(snap["burn_usd"]),
            base_treasury_usd=float(snap["treasury_usd"]),
            revenue_shock_pct=revenue_shock,
            tvl_shock_pct=tvl_shock,
            market_cap_shock_pct=mcap_shock,
            burn_adjustment_pct=burn_adj,
        )
        st.caption(
            "Stressed annualized revenue: "
            f"{_fmt_usd(stressed['stressed_annualized_revenue'])} | "
            f"Stressed multiple: {_fmt_num(stressed['stressed_multiple'])}x | "
            f"Stressed runway: {_fmt_num(stressed['stressed_runway'])} months"
        )

    tabs = st.tabs(["Overview", "Sustainability", "Valuation", "Report"])

    with tabs[0]:
        kpi_cards(
            [
                ("Revenue", _fmt_usd(float(snap["monthly_revenue_usd"])), _fmt_pct(float(snap["revenue_growth_mom_pct"]))),
                ("Annualized Rev", _fmt_usd(float(snap["annualized_revenue_usd"])), None),
                ("MC/Rev", f"{_fmt_num(float(snap['mc_rev_multiple']))}x", None),
                ("TVL", _fmt_usd(float(snap["tvl_usd"])), None),
                ("Treasury", _fmt_usd(float(snap["treasury_usd"])), None),
                ("Runway", _fmt_num(float(snap["runway_months"])), "months"),
            ]
        )
        c1, c2 = st.columns(2)
        c1.plotly_chart(
            px.line(mart_kpi, x="date", y=["monthly_revenue_usd", "monthly_fees_usd"], title="Revenue and Fees"),
            width="stretch",
        )
        c2.plotly_chart(
            px.line(mart_kpi, x="date", y=["month_end_tvl_usd", "month_end_market_cap_usd"], title="TVL and Market Cap"),
            width="stretch",
        )

    with tabs[1]:
        c1, c2 = st.columns(2)
        c1.plotly_chart(
            px.line(mart_kpi, x="date", y=["burn_usd", "runway_months"], title="Burn and Runway"),
            width="stretch",
        )
        c2.plotly_chart(
            px.line(mart_kpi, x="date", y=["revenue_tvl_ratio"], title="Revenue / TVL"),
            width="stretch",
        )

    with tabs[2]:
        st.plotly_chart(
            px.line(mart_kpi, x="date", y=["mc_rev_multiple"], title="MC / Annualized Revenue"),
            width="stretch",
        )

        rows = []
        for name in ("base", "bear", "bull"):
            p = PRESET_SCENARIOS[name]
            out = apply_scenario(
                base_revenue_usd=float(snap["monthly_revenue_usd"]),
                base_tvl_usd=float(snap["tvl_usd"]),
                base_market_cap_usd=float(snap["market_cap_usd"]),
                base_burn_usd=float(snap["burn_usd"]),
                base_treasury_usd=float(snap["treasury_usd"]),
                revenue_shock_pct=float(p["revenue_shock_pct"]),
                tvl_shock_pct=float(p["tvl_shock_pct"]),
                market_cap_shock_pct=float(p["market_cap_shock_pct"]),
                burn_adjustment_pct=float(p["burn_adjustment_pct"]),
            )
            rows.append(
                {
                    "Scenario": name.title(),
                    "Annualized Revenue": out["stressed_annualized_revenue"],
                    "MC/Rev": out["stressed_multiple"],
                    "Runway (months)": out["stressed_runway"],
                }
            )
        scenario_table = pd.DataFrame(rows)
        st.dataframe(
            scenario_table.style.format(
                {"Annualized Revenue": "${:,.0f}", "MC/Rev": "{:,.2f}x", "Runway (months)": "{:,.2f}"}
            ),
            width="stretch",
        )

    with tabs[3]:
        st.caption(
            "Methodology: monthly aggregation uses sum for fees/revenue and month-end last for TVL, price, market cap."
        )
        rows = []
        for name in ("base", "bear", "bull"):
            p = PRESET_SCENARIOS[name]
            out = apply_scenario(
                base_revenue_usd=float(snap["monthly_revenue_usd"]),
                base_tvl_usd=float(snap["tvl_usd"]),
                base_market_cap_usd=float(snap["market_cap_usd"]),
                base_burn_usd=float(snap["burn_usd"]),
                base_treasury_usd=float(snap["treasury_usd"]),
                revenue_shock_pct=float(p["revenue_shock_pct"]),
                tvl_shock_pct=float(p["tvl_shock_pct"]),
                market_cap_shock_pct=float(p["market_cap_shock_pct"]),
                burn_adjustment_pct=float(p["burn_adjustment_pct"]),
            )
            rows.append(
                {
                    "Scenario": name.title(),
                    "Annualized Revenue": out["stressed_annualized_revenue"],
                    "MC/Rev": out["stressed_multiple"],
                    "Runway (months)": out["stressed_runway"],
                }
            )
        scenario_table = pd.DataFrame(rows)

        pdf_bytes = build_investment_memo_pdf(protocol=protocol, mart=mart_kpi, snapshot=snap, scenario_table=scenario_table)
        st.download_button(
            "Download Investment Memo PDF",
            data=pdf_bytes,
            file_name=f"{protocol}_investment_memo.pdf",
            mime="application/pdf",
            width="stretch",
        )
