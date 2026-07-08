#!/usr/bin/env python3
"""Weekly US Stock Fund Flow Summary Generator
Runs as a cron job, outputs a Chinese summary of money flow for indices, sectors, and watchlist stocks.
"""

import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta, timezone

# ── Config ──────────────────────────────────────────────────────────
INDICES = {
    "SPY": "S&P 500",
    "QQQ": "纳斯达克100",
    "DIA": "道琼斯",
    "IWM": "罗素2000",
}

SECTORS = {
    "XLF": "金融",
    "XLK": "科技",
    "XLV": "医疗",
    "XLE": "能源",
    "XLI": "工业",
    "XLP": "必需消费",
    "XLU": "公用事业",
    "XLB": "材料",
    "XLY": "可选消费",
    "XLC": "通信",
    "IBB": "生物科技",
}

WATCHLIST = {
    "NVDA": "英伟达",
    "TSLA": "特斯拉",
    "GOOGL": "谷歌",
    "MSFT": "微软",
    "AMZN": "亚马逊",
    "MRVL": "迈威尔科技",
    "RKLB": "火箭实验室",
    "PLTR": "Palantir",
    "TSM": "台积电",
}

# ── Indicator Calculations ──────────────────────────────────────────

def calc_mfi(df, period=14):
    """Money Flow Index"""
    tp = (df["High"] + df["Low"] + df["Close"]) / 3
    rmf = tp * df["Volume"]
    flow = rmf.diff().gt(0).astype(int) * 2 - 1
    pos_mf = rmf * (flow == 1)
    neg_mf = rmf * (flow == -1)
    mf_ratio = pos_mf.rolling(period).sum() / neg_mf.rolling(period).sum().replace(0, np.nan)
    mfi = 100 - (100 / (1 + mf_ratio))
    return mfi


def calc_cmf(df, period=20):
    """Chaikin Money Flow"""
    hl = df["High"] - df["Low"]
    hl = hl.replace(0, np.nan)
    mfm = ((df["Close"] - df["Low"]) - (df["High"] - df["Close"])) / hl
    mfv = mfm * df["Volume"]
    cmf = mfv.rolling(period).sum() / df["Volume"].rolling(period).sum()
    return cmf


def calc_volume_trend(df, period=5):
    """Volume trend: recent avg volume vs prior period avg volume"""
    recent = df["Volume"].rolling(period).mean()
    prior = df["Volume"].shift(period).rolling(period).mean()
    ratio = (recent / prior).fillna(1)
    return ratio


def analyze_money_flow(ticker, name, period="3mo"):
    """Fetch data and calculate money flow indicators"""
    try:
        df = yf.download(ticker, period=period, auto_adjust=True, progress=False)
        if df.empty or len(df) < 30:
            return None

        df.columns = [h[0] for h in df.columns]  # flatten MultiIndex
        df["MFI"] = calc_mfi(df)
        df["CMF"] = calc_cmf(df)
        df["VolTrend"] = calc_volume_trend(df)

        latest = df.iloc[-1]
        prior = df.iloc[-6] if len(df) >= 6 else df.iloc[0]

        # Weekly price change
        price_chg = ((latest["Close"] / prior["Close"]) - 1) * 100

        # Money flow determination
        mfi_val = latest["MFI"]
        cmf_val = latest["CMF"]
        vol_trend = latest["VolTrend"]

        # Direction
        if mfi_val > 60 and cmf_val > 0.1:
            flow = "💰 强势流入"
            signal = "buy"
        elif mfi_val > 50 and cmf_val > 0:
            flow = "📈 温和流入"
            signal = "mild_buy"
        elif mfi_val < 40 and cmf_val < -0.1:
            flow = "💧 强势流出"
            signal = "sell"
        elif mfi_val < 50 and cmf_val < 0:
            flow = "📉 温和流出"
            signal = "mild_sell"
        else:
            flow = "➖ 中性"
            signal = "neutral"

        vol_status = "放量" if vol_trend > 1.2 else ("缩量" if vol_trend < 0.8 else "量平")

        return {
            "ticker": ticker,
            "name": name,
            "price": latest["Close"],
            "chg_pct": price_chg,
            "mfi": mfi_val,
            "cmf": cmf_val,
            "vol_trend": vol_trend,
            "flow": flow,
            "signal": signal,
            "vol_status": vol_status,
            "close": latest["Close"],
        }
    except Exception as e:
        return {"ticker": ticker, "name": name, "error": str(e)}


def summarize_group(results, title, detail=False):
    """Generate group summary"""
    if not results:
        return f"**{title}**\n  获取失败\n"

    lines = [f"**{title}**"]
    for r in results:
        if "error" in r:
            lines.append(f"  ❌ {r['ticker']} ({r['name']}): {r['error']}")
            continue
        arrow = "▲" if r["chg_pct"] > 0 else "▼"
        lines.append(
            f"  {arrow} {r['ticker']} {r['name']} "
            f"${r['close']:.1f} ({r['chg_pct']:+.1f}%) "
            f"MFI={r['mfi']:.0f} CMF={r['cmf']:+.3f} "
            f"{r['flow']} {r['vol_status']}"
        )
    return "\n".join(lines)


# ── Main ────────────────────────────────────────────────────────────
def generate_report_text():
    """Generate the report and return as a string"""
    lines = []
    now = datetime.now(timezone(timedelta(hours=-4))).strftime("%Y-%m-%d %H:%M")
    week_num = datetime.now().isocalendar()[1]

    lines.append(f"📊 <b>美股资金流向周报 — Week {week_num}</b>")
    lines.append(f"<i>生成时间: {now} ET</i>")
    lines.append("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")

    # 1) Indices
    lines.append("")
    idx_results = []
    for t, n in INDICES.items():
        r = analyze_money_flow(t, n)
        if r:
            idx_results.append(r)
    lines.append(summarize_group(idx_results, "📌 主要指数"))

    # 2) Sectors
    lines.append("")
    sec_results = []
    for t, n in SECTORS.items():
        r = analyze_money_flow(t, n)
        if r:
            sec_results.append(r)
    lines.append(summarize_group(sec_results, "🏭 行业板块"))

    # Sector ranking
    sec_sorted = sorted(
        [r for r in sec_results if "error" not in r],
        key=lambda x: x["cmf"],
        reverse=True,
    )
    lines.append("")
    lines.append("<b>🔥 资金流入TOP3（按CMF排序）:</b>")
    for r in sec_sorted[:3]:
        lines.append(f"  ✅ {r['ticker']} {r['name']} CMF={r['cmf']:+.3f} MFI={r['mfi']:.0f}")
    lines.append("<b>❄️ 资金流出TOP3:</b>")
    for r in sec_sorted[-3:]:
        lines.append(f"  ⚠️ {r['ticker']} {r['name']} CMF={r['cmf']:+.3f} MFI={r['mfi']:.0f}")

    # 3) Watchlist
    lines.append("")
    wl_results = []
    for t, n in WATCHLIST.items():
        r = analyze_money_flow(t, n)
        if r:
            wl_results.append(r)
    lines.append(summarize_group(wl_results, "🔭 自选个股"))

    # Strong signals
    strong_flows = [
        r for r in wl_results
        if "error" not in r and r["signal"] in ("buy", "sell")
    ]
    if strong_flows:
        lines.append("")
        lines.append("<b>⚠️ 资金流异常信号:</b>")
        for r in strong_flows:
            direction = "⚠️流入异常" if r["signal"] == "buy" else "🔴流出压力"
            lines.append(
                f"  {direction} {r['ticker']} {r['name']} "
                f"MFI={r['mfi']:.0f} CMF={r['cmf']:+.3f}"
            )

    # 4) Summary conclusion
    lines.append("")
    lines.append("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    lines.append("")
    
    # Count signals
    buy_count = sum(1 for r in wl_results if "error" not in r and r["signal"] in ("buy", "mild_buy"))
    sell_count = sum(1 for r in wl_results if "error" not in r and r["signal"] in ("sell", "mild_sell"))
    sec_buy = sum(1 for r in sec_results if "error" not in r and r["signal"] in ("buy", "mild_buy"))
    sec_sell = sum(1 for r in sec_results if "error" not in r and r["signal"] in ("sell", "mild_sell"))

    lines.append("<b>📋 本周小结</b>")
    if sec_buy > sec_sell:
        lines.append(f"  行业板块整体资金 {sec_buy}个流入 / {sec_sell}个流出，市场偏乐观")
    else:
        lines.append(f"  行业板块整体资金 {sec_buy}个流入 / {sec_sell}个流出，市场偏谨慎")
    
    if buy_count >= sell_count:
        lines.append(f"  关注个股 {buy_count}个资金流入 / {sell_count}个流出")
    else:
        lines.append(f"  关注个股 {buy_count}个资金流入 / {sell_count}个流出")
    lines.append("")
    lines.append("⚠️ <i>数据基于MFI(14) + Chaikin Money Flow(20)技术指标，仅供参考</i>")

    return "\n".join(lines)


def main():
    print(generate_report_text())


if __name__ == "__main__":
    main()
