#!/usr/bin/env python3
"""Generate and send weekly fund flow report via Telegram Bot"""
import os, sys, asyncio

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from weekly_fund_flow import generate_report_text
from telegram import Bot


async def send_report():
    token = os.environ.get("TG_BOT_TOKEN")
    chat_id = os.environ.get("TG_CHAT_ID")

    if not token or not chat_id:
        print("ERROR: TG_BOT_TOKEN and TG_CHAT_ID env vars required", file=sys.stderr)
        sys.exit(1)

    report = generate_report_text()

    # Telegram message limit is 4096 chars; split if needed
    max_len = 4000
    if len(report) <= max_len:
        bot = Bot(token)
        await bot.send_message(chat_id=chat_id, text=report, parse_mode="HTML")
        print(f"Report sent to {chat_id} ({len(report)} chars)")
    else:
        # Split into multiple messages
        parts = []
        current = []
        for line in report.split("\n"):
            current.append(line)
            if sum(len(l) + 1 for l in current) > max_len:
                parts.append("\n".join(current[:-1]))
                current = [current[-1]]
        if current:
            parts.append("\n".join(current))

        bot = Bot(token)
        for i, part in enumerate(parts):
            await bot.send_message(chat_id=chat_id, text=part, parse_mode="HTML")
            print(f"Part {i+1}/{len(parts)} sent ({len(part)} chars)")
        print(f"Report split into {len(parts)} messages, sent to {chat_id}")


if __name__ == "__main__":
    asyncio.run(send_report())
