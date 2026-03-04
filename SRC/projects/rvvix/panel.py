from __future__ import annotations

import numpy as np
import pandas as pd

from .config import STRESS_VIX_QUANTILE, VRP_HIGH_QUANTILE, VRP_LOW_QUANTILE
from .metrics import realized_vol


# =============================================================================
# 4) PIPELINE STEPS (pure transformations)
# =============================================================================
def build_panel(spy: pd.DataFrame, vix: pd.Series) -> pd.DataFrame:
    """
    4.1 Build aligned daily panel with SPY close, VIX and RV20.
    Output columns: SPY_Close, VIX, RV20, VRP
    """
    rv20 = realized_vol(spy["Close"])

    df = pd.DataFrame(
        {
            "SPY_Close": spy["Close"],
            "VIX": vix,
            "RV20": rv20,
        }
    ).dropna()

    df["VRP"] = df["VIX"] - df["RV20"]
    return df


def add_regimes_and_signals(df: pd.DataFrame) -> tuple[pd.DataFrame, float, float, float]:
    """
    4.2 Add regime + VRP signal columns.
    Returns:
      - df (mutated)
      - vix_p80
      - vrp_p10
      - vrp_p90
    """
    vix_p80 = df["VIX"].quantile(STRESS_VIX_QUANTILE)
    df["regime"] = np.where(df["VIX"] >= vix_p80, "stress", "normal")

    vrp_p10 = df["VRP"].quantile(VRP_LOW_QUANTILE)
    vrp_p90 = df["VRP"].quantile(VRP_HIGH_QUANTILE)
    df["vrp_signal"] = np.select(
        [df["VRP"] <= vrp_p10, df["VRP"] >= vrp_p90],
        ["cheap_protection", "expensive_protection"],
        default="neutral",
    )
    return df, vix_p80, vrp_p10, vrp_p90
