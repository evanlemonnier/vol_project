from __future__ import annotations

# =============================================================================
# 0) PROJECT SETTINGS (inputs / constants)
# =============================================================================
# 0.1 Data sources identifiers
STOOQ_SYMBOL_SPY = "spy.us"      # Stooq ticker for SPY
FRED_SERIES_VIX = "VIXCLS"       # FRED series id for VIX

# 0.2 Model / analytics parameters
RV_WINDOW_DAYS = 20              # realized vol rolling window (days)
TRADING_DAYS_PER_YEAR = 252      # annualization factor
STRESS_VIX_QUANTILE = 0.80       # regime threshold quantile for VIX
VRP_LOW_QUANTILE = 0.10          # cheap protection threshold
VRP_HIGH_QUANTILE = 0.90         # expensive protection threshold
RECENT_DAYS = 60                 # recent window for summary counts

# 0.3 Output file names
OUT_RESULTS_CSV = "results_daily.csv"
OUT_RESULTS_XLSX = "results_daily.xlsx"
OUT_TOP10_EXPENSIVE = "top10_expensive_protection.csv"
OUT_TOP10_CHEAP = "top10_cheap_protection.csv"
OUT_MONITOR_XLSX = "monitor.xlsx"
OUT_ALERTS_TXT = "alerts.txt"
OUT_DAILY_SNAPSHOT = "daily_snapshot.csv"

OUT_PLOT_RV_VS_VIX = "rv_vs_vix.png"
OUT_PLOT_VRP = "vrp.png"
OUT_PLOT_VRP_REGIME = "vrp_regime.png"

OUT_SUMMARY_TXT = "summary.txt"
OUT_DESK_NOTE_MD = "desk_note.md"

# 0.4 Caching / storage
RAW_DIRNAME = "data/raw"
CACHE_BACKFILL_DAYS = 5  # re-download last N days to handle revisions

# 0.5 Output policy (product mode)
EXPORT_MONITOR_ONLY = True        # main deliverable
EXPORT_ALERTS = True              # write alerts.txt
EXPORT_PROCESSED_DATA = False     # results_daily.csv/xlsx + top10
EXPORT_DEBUG_ARTIFACTS = False    # png + summary.txt + desk_note.md
