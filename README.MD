# Finance Portfolio (Streamlit)

Small portfolio app for finance (FP&A / markets / crypto) with a built-in RVVIX tool.
The RVVIX module downloads SPY (Stooq) and VIX (FRED), computes RV20 and a VRP proxy,
builds stress regimes, and exports desk-ready outputs.

## Setup (Windows / PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Run the Streamlit portfolio
Run from repo root:

```powershell
$env:PYTHONPATH = ".\src"
streamlit run .\src\app\main.py
```

## Run the RVVIX tool (CLI)
Run from repo root:

```powershell
$env:PYTHONPATH = ".\src"
python -m projects.rvvix.cli
```

## Run the Funding & Basis Crowd Monitor (CLI)
Run from repo root:

```powershell
$env:PYTHONPATH = ".\src"
python -m projects.funding_monitor.cli
```

## Outputs (overwritten each run)
- `reports/monitor.xlsx`
- `reports/alerts.txt`
- `reports/funding_monitor.xlsx`
- `reports/funding_alerts.txt`
- `data/raw/*_stooq_daily.csv` and `data/raw/*_fred_daily.csv`
- `data/processed/results_daily.csv`

## Optional outputs
If you enable debug flags in `src/projects/rvvix/config.py`, you will also get:

**Reports**
- `reports/rv_vs_vix.png`
- `reports/vrp.png`
- `reports/vrp_regime.png`
- `reports/summary.txt`
- `reports/desk_note.md`

**Data**
- `data/processed/results_daily.xlsx`
- `data/processed/top10_expensive_protection.csv`
- `data/processed/top10_cheap_protection.csv`

## DeFi Protocol Financial Analyzer (manual CSV mode)
The app now includes a `DeFi Analyzer` section that works only with local CSV files.
No external API calls are used.

### CSV placement
Put files in `data/` with this naming convention:
- `data/{protocol}_defillama.csv`
- `data/{protocol}_coingecko.csv`
- optional: `data/{protocol}_treasury.csv`

Examples:
- `data/uniswap_defillama.csv`
- `data/uniswap_coingecko.csv`
- `data/uniswap_treasury.csv`

### Required columns and templates
The UI contains template download buttons in the sidebar (`Data Manager`).
Synonyms are accepted (case-insensitive), e.g. `fees` -> `fees_usd`.

DefiLlama required:
- `date` (YYYY-MM-DD)
- `fees_usd` (or `fees`)
- `revenue_usd` (or `revenue`)
- `tvl_usd` (or `tvl`)

CoinGecko required:
- `date`
- `price_usd` (or `price`)
- `market_cap_usd` (or `market_cap`)
- optional: `volume_usd`

Treasury optional:
- `treasury_usd`
- optional `date` (single-row file also supported)

### Methodology assumptions
- Monthly frequency = month-end.
- Monthly fees and revenue = monthly sum.
- TVL / price / market cap = month-end last value.
- Burn proxy:
  - Fixed USD/month, or
  - % of monthly revenue.
- Runway (months) = treasury / burn.

### Limitations
- Manual refresh only (CSV replacement in `data/`).
- No live API connectivity.
- Output quality depends on source CSV completeness and mapping.
