from __future__ import annotations

# Binance Futures public API
BINANCE_FAPI_BASE = "https://fapi.binance.com"
ENDPOINT_FUNDING = "/fapi/v1/fundingRate"
ENDPOINT_PREMIUM_INDEX = "/fapi/v1/premiumIndex"
ENDPOINT_PREMIUM_INDEX_KLINES = "/fapi/v1/premiumIndexKlines"

# Symbol universe (configurable)
DEFAULT_SYMBOLS = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "XRPUSDT"]

# History and signal settings
LOOKBACK_DAYS = 540
FUNDING_QUANTILE_LOW = 0.10
FUNDING_QUANTILE_HIGH = 0.90
BASIS_QUANTILE_LOW = 0.10
BASIS_QUANTILE_HIGH = 0.90
MIN_OBS_FOR_SIGNALS = 30

# Request and retry policy
REQUEST_TIMEOUT_SEC = 20
MAX_RETRIES = 3
RETRY_BACKOFF_SEC = 1.0
PAGE_LIMIT = 1000

# Cache and outputs
RAW_DIRNAME = "data/raw"
REPORTS_DIRNAME = "reports"
CACHE_BACKFILL_DAYS = 7

OUT_MONITOR_XLSX = "funding_monitor.xlsx"
OUT_ALERTS_TXT = "funding_alerts.txt"

