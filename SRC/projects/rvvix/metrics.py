from __future__ import annotations

import numpy as np
import pandas as pd

from .config import RV_WINDOW_DAYS, TRADING_DAYS_PER_YEAR


# =============================================================================
# 2) METRICS
# =============================================================================
def realized_vol(
    close: pd.Series,
    window: int = RV_WINDOW_DAYS,
    trading_days: int = TRADING_DAYS_PER_YEAR,
) -> pd.Series:
    """
    2.1 Realized volatility
    - log returns rolling std
    - annualized
    - expressed in percent
    """
    r = np.log(close).diff()
    return r.rolling(window).std() * np.sqrt(trading_days) * 100.0
