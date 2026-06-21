import discord
import requests
import json
from discord.ext import commands

class SellAuthAnalytics(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        with open("configs/sellauth.json") as f:
            config = json.load(f)

        self.api_key = config["SELLAUTH_API_KEY"]
        self.shop_id = config["SHOP_ID"]
        self.base_url = config["SELLAUTH_BASE_URL"]

    # ---------------- FETCH ANALYTICS ---------------- #

    def fetch_analytics(self):
        url = f"{self.base_url}/shops/{self.shop_id}/analytics"

        headers = {
            "Authorization": f"Bearer {self.api_key}"
        }

        response = requests.get(url, headers=headers)
        return response.json()

    # ---------------- COMMAND ---------------- #

    @commands.command()
    async def analytics(self, ctx):

        msg = await ctx.send("📊 Fetching analytics...")

        try:
            data = self.fetch_analytics()

            embed = discord.Embed(
                title="📈 SellAuth Shop Analytics",
                color=discord.Color.blue()
            )

            embed.add_field(
                name="💰 Revenue",
                value=f"${data.get('revenue', 0)}",
                inline=True
            )

            embed.add_field(
                name="🛒 Orders",
                value=data.get("orders", 0),
                inline=True
            )

            embed.add_field(
                name="👥 Customers",
                value=data.get("customers", 0),
                inline=True
            )

            embed.add_field(
                name="📊 Revenue Change",
                value=f"{data.get('revenueChange', 0)}%",
                inline=True
            )

            embed.add_field(
                name="📦 Orders Change",
                value=f"{data.get('ordersChange', 0)}%",
                inline=True
            )

            embed.add_field(
                name="👤 Customers Change",
                value=f"{data.get('customersChange', 0)}%",
                inline=True
            )

            embed.set_footer(text="SellAuth Analytics Overview")

            await msg.edit(content=None, embed=embed, delete_after=8)

        except Exception as e:
            await msg.edit(content=f"❌ API Error: {e}")

async def setup(bot):
    cog = SellAuthAnalytics(bot)
    await bot.add_cog(cog)
