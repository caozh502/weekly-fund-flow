# Weekly US Stock Fund Flow Report

每周一自动生成的美股资金流向周报，推送到 Telegram。

## 功能

- 📌 **四大指数** — SPY / QQQ / DIA / IWM 资金流向分析
- 🏭 **11个行业板块** — 按 Chaikin Money Flow 排序，TOP3 流入/流出
- 🔭 **自选个股** — NVDA / TSLA / GOOGL / MSFT / AMZN / MRVL / RKLB / PLTR / TSM
- ⚠️ **异常信号** — MFI(14) + CMF(20) 双指标联合判断资金流入/流出强度

## 指标说明

| 指标 | 说明 |
|------|------|
| **MFI (Money Flow Index)** | 0-100，>60 流入强势，<40 流出压力 |
| **CMF (Chaikin Money Flow)** | 结合量价，>0 流入，<0 流出 |
| **VolTrend** | 近期成交量 vs 前期比值，>1.2 放量，<0.8 缩量 |

## 安装

```bash
pip install yfinance pandas numpy
```

## 运行

```bash
python weekly_fund_flow.py
```

## 定时任务（Hermes Agent）

```bash
hermes cron create \
  --name "Weekly Fund Flow" \
  --schedule "0 12 * * 1" \
  --no-agent \
  --script weekly_fund_flow.py \
  --deliver telegram:CHAT_ID
```
