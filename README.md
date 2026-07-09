<p align="center">
  <a href="README.zh.md">[CN] Chinese</a>
  |
  <a href="README.md">[EN] English</a>
</p>

# Weekly US Stock Fund Flow Report

Automatically generates a weekly US stock fund flow report with MFI, CMF, and volume trend analysis for major indices, sectors, and watchlist stocks.

[GitHub](https://github.com/caozh502/weekly-fund-flow)

## Features

| Category | Coverage |
|----------|----------|
| Indices | SPY / QQQ / DIA / IWM |
| Sectors | 11 sector ETFs (XLF/XLK/XLV...) ranked by CMF |
| Watchlist | NVDA / TSLA / GOOGL / MSFT / AMZN / MRVL / RKLB / PLTR / TSM |
| Signals | Dual-indicator (MFI + CMF) for strong inflow/outflow alerts |

## Indicator Reference

| Indicator | Description |
|-----------|-------------|
| MFI (Money Flow Index) | 0-100, >60 strong inflow, <40 outflow pressure |
| CMF (Chaikin Money Flow) | Volume-weighted, >0 inflow, <0 outflow |
| VolTrend | Recent volume vs prior period ratio, >1.2 surging, <0.8 shrinking |

## Quick Start

```bash
pip install yfinance pandas numpy
python weekly_fund_flow.py
```

## Scheduling (Hermes Agent)

```bash
hermes cron create \
  --name "Weekly Fund Flow" \
  --schedule "0 12 * * 1" \
  --no-agent \
  --script weekly_fund_flow.py \
  --deliver telegram:CHAT_ID
```

---
_Weekly US Stock Fund Flow Report - [GitHub](https://github.com/caozh502/weekly-fund-flow)_
