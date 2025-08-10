import os
import asyncio
import logging
from aiohttp import web
import discord
from discord.ext import commands, tasks

# ====== CONFIG ======
TARGET_USER_ID = 181279758238089216
FORCED_NAME = "kieth"
# Paste your token between the quotes below for a quick local test,
# or set DISCORD_TOKEN as an environment variable on Railway.
TOKEN = os.getenv("DISCORD_TOKEN") or "PASTE_YOUR_TOKEN_HERE"
PORT = int(os.getenv("PORT", "8080"))  # Railway provides PORT

# ====== LOGGING ======
logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
log = logging.getLogger("kieth-bot")

# ====== DISCORD BOT ======
intents = discord.Intents.default()
intents.members = True  # required for member events and editing nicks
intents.guilds = True

bot = commands.Bot(command_prefix="!", intents=intents)

async def force_nick(member: discord.Member):
    """Force nickname if possible."""
    try:
        if member.guild.me is None:
            return
        # Must have Manage Nicknames and be higher than target in role hierarchy
        perms = member.guild.me.guild_permissions
        if not perms.manage_nicknames:
            log.warning(f"[{member.guild.name}] Missing Manage Nicknames.")
            return
        if member.top_role >= member.guild.me.top_role:
            log.warning(f"[{member.guild.name}] Can't edit {member} (role higher/equal).")
            return

        if member.nick != FORCED_NAME:
            await member.edit(nick=FORCED_NAME, reason="Auto-enforce nickname")
            log.info(f"[{member.guild.name}] Set {member} -> '{FORCED_NAME}'")
    except discord.Forbidden:
        log.warning(f"[{member.guild.name}] Forbidden editing {member}.")
    except discord.HTTPException as e:
        log.warning(f"[{member.guild.name}] HTTP error editing {member}: {e}")

@bot.event
async def on_ready():
    log.info(f"Bot online as {bot.user} in {len(bot.guilds)} guild(s).")
    enforce_everywhere.start()

@bot.event
async def on_member_update(before: discord.Member, after: discord.Member):
    if after.id == TARGET_USER_ID:
        await force_nick(after)

@bot.event
async def on_member_join(member: discord.Member):
    if member.id == TARGET_USER_ID:
        await force_nick(member)

@tasks.loop(minutes=10)
async def enforce_everywhere():
    """Periodic safety net in case an event was missed."""
    for guild in bot.guilds:
        try:
            member = guild.get_member(TARGET_USER_ID)
            if member is None:
                # Try fetching if not cached
                try:
                    member = await guild.fetch_member(TARGET_USER_ID)
                except discord.NotFound:
                    continue
            await force_nick(member)
        except Exception as e:
            log.warning(f"[{guild.name}] Periodic enforce error: {e}")

# ====== KEEP-ALIVE WEB SERVER (Railway Web Service) ======
async def handle_root(request):
    return web.Response(text="ok")

async def handle_health(request):
    return web.Response(text="healthy")

async def start_web_app():
    app = web.Application()
    app.router.add_get("/", handle_root)
    app.router.add_get("/health", handle_health)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", PORT)
    await site.start()
    log.info(f"Health server on 0.0.0.0:{PORT}")

async def main():
    if TOKEN == "PASTE_YOUR_TOKEN_HERE":
        raise SystemExit("Edit main.py and paste your token, or set DISCORD_TOKEN on Railway.")
    await start_web_app()
    await bot.start(TOKEN)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
