# Discord → Telegram forwarder

Forwards messages from specific Discord channels into a Telegram group, in real time.

⚠️ **This uses a Discord *user* token (self-bot). Automating a user account violates
Discord's ToS and can get your account banned.** Personal use, your risk.

## Setup

1. **Install deps** (one time):
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Fill in `.env`:**
   - `TELEGRAM_BOT_TOKEN` — already set (from @BotFather).
   - `TELEGRAM_CHAT_ID` — add the bot to your group, then add @RawDataBot to the
     group briefly to read the chat ID. It's a **negative** number.
   - `WATCH_CHANNEL_IDS` — Discord → Settings → Advanced → enable Developer Mode,
     then right-click each channel → Copy Channel ID. Comma-separated.
   - `DISCORD_USER_TOKEN` — your user token (see below).

3. **Run:**
   ```bash
   source .venv/bin/activate
   python main.py
   ```
   Leave it running. To run 24/7 even when your Mac sleeps, put it on a small VPS
   or Fly.io box.

## Getting your Discord user token

In a browser on discord.com: open DevTools (Cmd+Option+I) → Network tab → send/load
any message → click a request → Headers → copy the `authorization` value. That's your
user token. Never share it; it's full access to your account.

## Deploy on an always-on Mac (e.g. a Mac mini)

The repo does **not** include `.env` (it's gitignored — never commit tokens). Get the
values from whoever set it up, sent privately.

```bash
git clone <repo-url> discord-telegram
cd discord-telegram
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# create .env with the shared values, then test it runs:
python main.py        # Ctrl+C once you see "Logged in as ..."
```

### Keep it running 24/7 (survives reboots) with launchd

1. Edit the paths in `com.haven.forwarder.plist` to match where you cloned it
   (replace `/REPLACE/WITH/PATH/TO`).
2. Install and start it:
   ```bash
   cp com.haven.forwarder.plist ~/Library/LaunchAgents/
   launchctl load ~/Library/LaunchAgents/com.haven.forwarder.plist
   ```
3. It now starts on login/boot and restarts itself if it crashes. Logs go to
   `forwarder.log` / `forwarder.err` in the project folder.

Manage it:
```bash
launchctl unload ~/Library/LaunchAgents/com.haven.forwarder.plist   # stop
launchctl load   ~/Library/LaunchAgents/com.haven.forwarder.plist   # start
```

> Note: macOS still sleeps unless told not to. On the Mac mini set
> System Settings → Energy → "Prevent automatic sleeping" on, or run
> `sudo pmset -a sleep 0`.
