import discord
import json
import os
import asyncio
from discord.ext import commands

# ---------------- CONFIG ---------------- #
with open("configs/bot.json") as f:
    bot_config = json.load(f)

BOT_TOKEN = bot_config["BOT_TOKEN"]

# Cogs load
ignorefiles = []
loadfolders = ["cogs"]

# ---------------------------------------- #
intents = discord.Intents.all()

bot = commands.Bot(
    command_prefix=".",
    intents=intents
)

@bot.event
async def on_ready():
    print("=" * 40)
    print(f"✅ Logged in as {bot.user}")
    print("🚀 Bot is ready!")

# ---------------- LOAD COGS SYSTEM ---------------- #
async def load_all_cogs():
    for folder in loadfolders:

        if not os.path.exists(folder):
            print(f"⚠ Folder not found: {folder}")
            continue

        for filename in os.listdir(folder):

            if filename.endswith(".py") and filename not in ignorefiles:

                extension = f"{folder}.{filename[:-3]}"

                try:
                    await bot.load_extension(extension)
                    print(f"✅ Loaded: {extension}")

                except Exception as e:
                    print(f"❌ Failed to load {extension}")
                    print(f"Error: {e}")

async def main():
    async with bot:
        await load_all_cogs()
        await bot.start(BOT_TOKEN)

# ---------------- RUN ---------------- #
asyncio.run(main())
