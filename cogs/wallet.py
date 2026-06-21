import discord
import requests
import json
from discord.ext import commands

class SellAuthWallet(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        with open("configs/sellauth.json") as f:
            config = json.load(f)

        self.api_key = config["SELLAUTH_API_KEY"]
        self.shop_id = config["SHOP_ID"]
        self.base_url = config["SELLAUTH_BASE_URL"]

    def fetch_balances(self):
        url = f"{self.base_url}/shops/{self.shop_id}/payouts/balances"

        headers = {
            "Authorization": f"Bearer {self.api_key}"
        }

        response = requests.get(url, headers=headers)
        return response.json()

    @commands.command()
    async def wallet(self, ctx):
        """
        This will be attached under .sellauth manually
        """
        msg = await ctx.send("🔄 Fetching wallet balances...")

        try:
            data = self.fetch_balances()

            btc = data.get("btc", {})
            ltc = data.get("ltc", {})
            addresses = data.get("addresses", {})

            embed = discord.Embed(
                title="💰 SellAuth Wallet Balances",
                color=discord.Color.gold()
            )

            embed.add_field(
                name="₿ Bitcoin (BTC)",
                value=(
                    f"BTC: `{btc.get('btc', 0)}`\n"
                    f"USD: `${btc.get('usd', 0)}`\n"
                    f"Address: `{addresses.get('btc') or 'Not Set'}`"
                ),
                inline=False
            )

            embed.add_field(
                name="Ł Litecoin (LTC)",
                value=(
                    f"LTC: `{ltc.get('ltc') or 0}`\n"
                    f"USD: `${ltc.get('usd') or 0}`\n"
                    f"Address: `{addresses.get('ltc') or 'Not Set'}`"
                ),
                inline=False
            )

            await msg.edit(content=None, embed=embed, delete_after=5)

        except Exception as e:
            await msg.edit(content=f"❌ API Error: {e}")

async def setup(bot):
    cog = SellAuthWallet(bot)
    await bot.add_cog(cog)

    # Attach wallet command under existing sellauth group
    group = bot.get_command("sellauth")
    if group:
        group.add_command(cog.wallet)
