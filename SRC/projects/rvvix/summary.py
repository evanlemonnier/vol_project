from __future__ import annotations

import pandas as pd


# =============================================================================
# 5) SUMMARY (KPIs + narrative)
# =============================================================================
def _percentile_of_latest(series: pd.Series) -> float:
    if series.empty:
        return float("nan")
    return float(series.rank(pct=True).iloc[-1] * 100.0)


def _stress_streak_days(df: pd.DataFrame) -> int:
    if df.empty or "regime" not in df.columns:
        return 0
    streak = 0
    for value in reversed(df["regime"].tolist()):
        if value != "stress":
            break
        streak += 1
    return streak


def _build_so_what(latest_regime: str, latest_signal: str) -> str:
    if latest_regime == "stress" and latest_signal != "neutral":
        return f"Stress regime with {latest_signal}; consider tightening risk or hedging."
    if latest_regime == "stress":
        return "Stress regime; consider tightening risk or hedging."
    if latest_signal == "cheap_protection":
        return "Protection looks cheap; consider adding hedges."
    if latest_signal == "expensive_protection":
        return "Protection looks expensive; consider reducing hedge spend."
    return "Regime normal and VRP neutral; maintain current posture."


def build_summary(
    df: pd.DataFrame,
    vix_p80: float,
    vrp_p10: float,
    vrp_p90: float,
    recent_days: int,
) -> dict:
    if df.empty:
        raise ValueError("build_summary() received an empty dataframe.")

    recent = df.tail(recent_days)

    latest = df.iloc[-1]
    latest_date = str(df.index.max().date())

    summary = {
        "latest_date": latest_date,
        "latest_vix": float(latest["VIX"]),
        "latest_rv20": float(latest["RV20"]),
        "latest_vrp": float(latest["VRP"]),
        "latest_regime": str(latest["regime"]),
        "latest_signal": str(latest["vrp_signal"]),
        "vix_percentile": _percentile_of_latest(df["VIX"]),
        "rv20_percentile": _percentile_of_latest(df["RV20"]),
        "vrp_percentile": _percentile_of_latest(df["VRP"]),
        "vix_p80_stress": float(vix_p80),
        "vrp_p10": float(vrp_p10),
        "vrp_p90": float(vrp_p90),
        "stress_streak_days": int(_stress_streak_days(df)),
        "recent_stress_days": int((recent["regime"] == "stress").sum()),
        "recent_cheap_days": int((recent["vrp_signal"] == "cheap_protection").sum()),
        "recent_expensive_days": int((recent["vrp_signal"] == "expensive_protection").sum()),
    }

    summary["so_what"] = _build_so_what(summary["latest_regime"], summary["latest_signal"])

    return summary
