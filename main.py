"""
Forward messages from specific Discord channels to a Telegram group.

This logs in with a Discord USER token (self-bot), which is against Discord's
ToS and can get your account banned. Personal use, your call. Keep .env secret.
"""

import os
import asyncio
import html

import aiohttp
import discord
from dotenv import load_dotenv

load_dotenv()

TELEGRAM_BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
TELEGRAM_CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
DISCORD_USER_TOKEN = os.environ["DISCORD_USER_TOKEN"]
WATCH_CHANNEL_IDS = {
    int(cid.strip())
    for cid in os.environ.get("WATCH_CHANNEL_IDS", "").split(",")
    if cid.strip()
}

TELEGRAM_API = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"

client = discord.Client()
session: aiohttp.ClientSession | None = None


async def send_to_telegram(text: str) -> None:
    assert session is not None
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }
    async with session.post(TELEGRAM_API, json=payload) as resp:
        if resp.status != 200:
            body = await resp.text()
            print(f"[telegram] failed ({resp.status}): {body}")


def format_message(message: discord.Message) -> str:
    author = html.escape(message.author.display_name)
    channel = html.escape(getattr(message.channel, "name", "channel"))
    body = html.escape(message.content) if message.content else ""

    # Append any attachment links (images, files, etc.)
    if message.attachments:
        links = "\n".join(a.url for a in message.attachments)
        body = f"{body}\n{links}".strip()

    if not body:
        body = "<i>(no text content)</i>"

    return f"<b>{author}</b> in <b>#{channel}</b>\n{body}\n\n{message.jump_url}"


@client.event
async def on_ready() -> None:
    global session
    session = aiohttp.ClientSession()
    print(f"Logged in as {client.user} — watching {len(WATCH_CHANNEL_IDS)} channel(s).")


@client.event
async def on_message(message: discord.Message) -> None:
    if message.channel.id not in WATCH_CHANNEL_IDS:
        return
    try:
        await send_to_telegram(format_message(message))
    except Exception as e:  # keep the bot alive on any single failure
        print(f"[forward] error: {e}")


async def main() -> None:
    try:
        await client.start(DISCORD_USER_TOKEN)
    finally:
        if session:
            await session.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nStopped.")
