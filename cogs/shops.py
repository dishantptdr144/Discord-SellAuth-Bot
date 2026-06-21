import discord
import requests
import json
from discord.ext import commands

class SellAuthShop(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        with open("configs/sellauth.json") as f:
            config = json.load(f)

        self.api_key = config["SELLAUTH_API_KEY"]
        self.shop_id = config["SHOP_ID"]
        self.base_url = config["SELLAUTH_BASE_URL"]

    # ---------------- API CALLS ---------------- #

    def fetch_stats(self):
        url = f"{self.base_url}/shops/{self.shop_id}/stats"
        headers = {"Authorization": f"Bearer {self.api_key}"}
        return requests.get(url, headers=headers).json()

    def fetch_shop(self):
        url = f"{self.base_url}/shops/{self.shop_id}"
        headers = {"Authorization": f"Bearer {self.api_key}"}
        return requests.get(url, headers=headers).json()

    # ---------------- COMMAND ---------------- #

    @commands.command()
    async def shop(self, ctx):

        msg = await ctx.send("🏪 Fetching shop details...")

        try:
            stats = self.fetch_stats()
            shop = self.fetch_shop()

            embed = discord.Embed(
                title=f"🏪 {shop.get('name', 'SellAuth Shop')}",
                description=shop.get("description", "No description."),
                color=discord.Color.purple()
            )

            embed.add_field(
                name="🆔 Shop ID",
                value=shop.get("id"),
                inline=True
            )

            embed.add_field(
                name="🌐 Subdomain",
                value=shop.get("subdomain"),
                inline=True
            )

            embed.add_field(
                name="🔗 Shop URL",
                value=shop.get("url"),
                inline=False
            )

            embed.add_field(
                name="📦 Products Sold",
                value=stats.get("products_sold", 0),
                inline=True
            )

            embed.add_field(
                name="👥 Total Customers",
                value=stats.get("total_customers", 0),
                inline=True
            )

            embed.add_field(
                name="⭐ Average Rating",
                value=stats.get("average_rating", 0),
                inline=True
            )

            embed.add_field(
                name="💬 Total Feedbacks",
                value=stats.get("total_feedbacks", 0),
                inline=True
            )

            embed.add_field(
                name="💳 Payment Methods",
                value=", ".join(
                    [pm.get("name") for pm in shop.get("payment_methods", [])]
                ) or "None",
                inline=False
            )

            embed.set_footer(
                text=f"Created: {shop.get('created_at')} • Updated: {shop.get('updated_at')}"
            )

            await msg.edit(content=None, embed=embed, delete_after=8)

        except Exception as e:
            await msg.edit(content=f"❌ API Error: {e}")

async def setup(bot):
    cog = SellAuthShop(bot)
    await bot.add_cog(cog)
