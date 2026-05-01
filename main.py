import requests
import asyncio
from telegram import Bot
from telegram.constants import ParseMode
import os

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
DEXSCREENER_URL = "https://api.dexscreener.com/latest/dex/pairs/bsc"

bot = Bot(token=BOT_TOKEN)

def get_bnb_tokens():
    try:
        r = requests.get(DEXSCREENER_URL, timeout=10)
        r.raise_for_status()
        pairs = r.json().get("pairs", [])

        tokens = {}
        for pair in pairs:
            token = pair.get("baseToken", {})
            address = token.get("address")
            if address and address not in tokens:
                tokens[address] = {
                    "name": token.get("name", "Unknown"),
                    "symbol": token.get("symbol", "???"),
                    "address": address
                }
        return list(tokens.values())
    except Exception as e:
        print(f"Fejl ved hentning: {e}")
        return []

async def send_token_list():
    tokens = get_bnb_tokens()
    if not tokens:
        await bot.send_message(CHAT_ID, "Kunne ikke hente tokens fra Dexscreener.")
        return

    message = f"*BNB Chain Tokens*\nFundet {len(tokens)} unikke tokens:\n\n"

    for i, t in enumerate(tokens[:50], 1):
        message += f"{i}. *{t['name']}* ({t['symbol']})\n`{t['address']}`\n\n"
        if len(message) > 3500:
            await bot.send_message(CHAT_ID, message, parse_mode=ParseMode.MARKDOWN)
            message = ""

    if message:
        await bot.send_message(CHAT_ID, message, parse_mode=ParseMode.MARKDOWN)

if __name__ == "__main__":
    asyncio.run(send_token_list())
