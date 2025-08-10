# Discord Kieth Enforcer — Railway (Placeholder Token)

Forces the **server nickname** of Discord user ID `181279758238089216` to `kieth`.
Ready for Railway. Token is a placeholder you replace locally, or provide via env var.

## Use Locally (quick test)
1) Open `main.py`. Replace `PASTE_YOUR_TOKEN_HERE` with your Discord bot token.
2) `pip install -r requirements.txt`
3) `python main.py`

## Deploy on Railway (recommended)
1) Push this folder to GitHub.
2) Railway → New Project → Deploy from GitHub.
3) Variables → add `DISCORD_TOKEN` = your bot token.
4) Discord Dev Portal → Bot → enable **Server Members Intent**.
5) Invite the bot with **Manage Nicknames** and keep bot's role **above** target.
6) Deploy. Logs should show: `Bot online ...`

Endpoints: `/` (ok), `/health` (healthy). Periodic re-enforce every 10 minutes.
