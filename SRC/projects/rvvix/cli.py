from __future__ import annotations

from pathlib import Path

import pandas as pd

from . import config
from .alerts import write_alerts
from .exports_excel import export_monitor_excel
from .panel import add_regimes_and_signals, build_panel
from .sources import load_or_update_cached_stooq, load_or_update_cached_vix
from .summary import build_summary


# =============================================================================
# 8) OPTIONAL EXPORTS (data / plots)
# =============================================================================
def _write_text(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8")


def export_outputs(df: pd.DataFrame, processed_dir: Path) -> dict:
    out_csv = processed_dir / config.OUT_RESULTS_CSV
    out_xlsx = processed_dir / config.OUT_RESULTS_XLSX

    df.to_csv(out_csv, index=True)
    df.to_excel(out_xlsx, index=True)

    top_expensive = df.sort_values("VRP", ascending=False).head(10)
    top_cheap = df.sort_values("VRP", ascending=True).head(10)

    out_top_expensive = processed_dir / config.OUT_TOP10_EXPENSIVE
    out_top_cheap = processed_dir / config.OUT_TOP10_CHEAP

    top_expensive.to_csv(out_top_expensive)
    top_cheap.to_csv(out_top_cheap)

    return {
        "out_csv": out_csv,
        "out_xlsx": out_xlsx,
        "out_top_expensive": out_top_expensive,
        "out_top_cheap": out_top_cheap,
    }


def generate_reports(
    df: pd.DataFrame,
    reports_dir: Path,
    vix_p80: float,
    vrp_p10: float,
    vrp_p90: float,
) -> dict:
    if df.empty:
        raise ValueError("generate_reports() received an empty dataframe.")

    import matplotlib.pyplot as plt

    out_rv_vs_vix = reports_dir / config.OUT_PLOT_RV_VS_VIX
    out_vrp = reports_dir / config.OUT_PLOT_VRP
    out_vrp_regime = reports_dir / config.OUT_PLOT_VRP_REGIME

    ax = df[["RV20", "VIX"]].plot(figsize=(10, 5))
    ax.set_title("Realized Vol (20d) vs VIX")
    ax.set_xlabel("Date")
    ax.set_ylabel("Vol (%)")
    fig = ax.get_figure()
    fig.tight_layout()
    fig.savefig(out_rv_vs_vix, dpi=150)
    plt.close(fig)

    ax = df["VRP"].plot(figsize=(10, 4))
    ax.set_title("VRP proxy = VIX - RV20")
    ax.set_xlabel("Date")
    ax.set_ylabel("Vol points")
    fig = ax.get_figure()
    fig.tight_layout()
    fig.savefig(out_vrp, dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(df.index, df["VRP"].values, label="VRP")

    stress = (df["regime"] == "stress").astype(int)
    in_block = False
    start = None

    for i in range(len(df)):
        if stress.iat[i] == 1 and not in_block:
            in_block = True
            start = df.index[i]
        if in_block and (stress.iat[i] == 0 or i == len(df) - 1):
            end = df.index[i] if stress.iat[i] == 0 else df.index[i]
            ax.axvspan(start, end, alpha=0.2)
            in_block = False

    ax.set_title("VRP with Stress Regime Shading (VIX >= P80)")
    ax.set_xlabel("Date")
    ax.set_ylabel("Vol points")
    fig.tight_layout()
    fig.savefig(out_vrp_regime, dpi=150)
    plt.close(fig)

    recent = df.tail(config.RECENT_DAYS)

    summary = {
        "start": str(df.index.min().date()),
        "end": str(df.index.max().date()),
        "n_days": int(df.shape[0]),
        "vix_mean": float(df["VIX"].mean()),
        "rv20_mean": float(df["RV20"].mean()),
        "vrp_mean": float(df["VRP"].mean()),
        "vrp_p10": float(vrp_p10),
        "vrp_p90": float(vrp_p90),
        "vix_p80_stress": float(vix_p80),
        "recent_stress_days": int((recent["regime"] == "stress").sum()),
        "recent_expensive_days": int((recent["vrp_signal"] == "expensive_protection").sum()),
        "recent_cheap_days": int((recent["vrp_signal"] == "cheap_protection").sum()),
        "latest_date": str(df.index.max().date()),
        "latest_vix": float(df["VIX"].iloc[-1]),
        "latest_rv20": float(df["RV20"].iloc[-1]),
        "latest_vrp": float(df["VRP"].iloc[-1]),
        "latest_regime": str(df["regime"].iloc[-1]),
        "latest_signal": str(df["vrp_signal"].iloc[-1]),
    }

    out_summary = reports_dir / config.OUT_SUMMARY_TXT
    summary_txt = "\n".join(f"{k}: {v}" for k, v in summary.items())
    _write_text(out_summary, summary_txt)

    out_desk_note = reports_dir / config.OUT_DESK_NOTE_MD
    desk_note = f"""# RV vs VIX (VRP) - Desk Note

**Period:** {summary['start']} -> {summary['end']}  
**Observations:** {summary['n_days']}

## Key numbers
- **Mean VIX:** {summary['vix_mean']:.2f}
- **Mean RV20:** {summary['rv20_mean']:.2f}
- **Mean VRP:** {summary['vrp_mean']:.2f}
- **VRP P10 / P90:** {summary['vrp_p10']:.2f} / {summary['vrp_p90']:.2f}
- **Stress threshold (VIX P80):** {summary['vix_p80_stress']:.2f}

## Latest snapshot
- **Date:** {summary['latest_date']}
- **VIX / RV20 / VRP:** {summary['latest_vix']:.2f} / {summary['latest_rv20']:.2f} / {summary['latest_vrp']:.2f}
- **Regime:** {summary['latest_regime']}
- **Signal:** {summary['latest_signal']}

## Recent {config.RECENT_DAYS} trading days
- Stress days: {summary['recent_stress_days']} / {config.RECENT_DAYS}  
- Expensive protection days: {summary['recent_expensive_days']} / {config.RECENT_DAYS}  
- Cheap protection days: {summary['recent_cheap_days']} / {config.RECENT_DAYS}  

## Interpretation (simple)
- **VRP high** => implied vol priced above realized moves (protection expensive / uncertainty priced).
- **VRP low** => implied vol relatively cheap vs realized (often after calm or after RV spikes fade).

## Caveats
- VIX is a proxy for ~30d implied vol on S&P 500; RV20 is realized vol estimate on SPY.
- This is a monitoring tool, not a trading strategy (no bid/ask, no execution assumptions).
"""
    _write_text(out_desk_note, desk_note)

    out_monitor = export_monitor_excel(df, summary, reports_dir)

    return {
        "out_rv_vs_vix": out_rv_vs_vix,
        "out_vrp": out_vrp,
        "out_vrp_regime": out_vrp_regime,
        "out_summary": out_summary,
        "out_desk_note": out_desk_note,
        "out_monitor": out_monitor,
    }


# =============================================================================
# 9) MAIN (orchestrator)
# =============================================================================
def main() -> None:
    root = Path(__file__).resolve().parents[3]
    processed_dir = root / "data" / "processed"
    reports_dir = root / "reports"
    processed_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    raw_dir = root / config.RAW_DIRNAME
    spy = load_or_update_cached_stooq(config.STOOQ_SYMBOL_SPY, raw_dir)
    vix = load_or_update_cached_vix(raw_dir)

    df = build_panel(spy, vix)
    df, vix_p80, vrp_p10, vrp_p90 = add_regimes_and_signals(df)

    summary = build_summary(df, vix_p80, vrp_p10, vrp_p90, recent_days=config.RECENT_DAYS)

    monitor_path = export_monitor_excel(df, summary, reports_dir)

    alerts_path = None
    if config.EXPORT_ALERTS:
        alerts_path = write_alerts(df, reports_dir)

    export_paths = None
    report_paths = None

    if config.EXPORT_PROCESSED_DATA:
        export_paths = export_outputs(df, processed_dir)

    if config.EXPORT_DEBUG_ARTIFACTS:
        report_paths = generate_reports(df, reports_dir, vix_p80, vrp_p10, vrp_p90)

    print("Done")
    print(f"- Cache raw: {raw_dir}")
    print(f"- Monitor:   {monitor_path}")
    if alerts_path:
        print(f"- Alerts:    {alerts_path}")

    if export_paths:
        print(f"- Data CSV:  {export_paths['out_csv']}")
        print(f"- Data XLSX: {export_paths['out_xlsx']}")
        print(f"- Events:    {export_paths['out_top_expensive']} , {export_paths['out_top_cheap']}")

    if report_paths:
        print(f"- Plots:     {report_paths['out_rv_vs_vix']} , {report_paths['out_vrp']} , {report_paths['out_vrp_regime']}")
        print(f"- Notes:     {report_paths['out_desk_note']} , {report_paths['out_summary']}")


if __name__ == "__main__":
    main()
