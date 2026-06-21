import discord
import requests
import json
from discord.ext import commands

class SellAuth(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        with open("configs/sellauth.json") as f:
            config = json.load(f)

        self.api_key = config["SELLAUTH_API_KEY"]
        self.shop_id = config["SHOP_ID"]
        self.base_url = config["SELLAUTH_BASE_URL"]

    # ---------------- API REQUEST ---------------- #

    def fetch_customer(self, email=None, discord_id=None):

        url = f"{self.base_url}/shops/{self.shop_id}/customers"

        headers = {
            "Authorization": f"Bearer {self.api_key}"
        }

        payload = {
            "page": 1,
            "perPage": 1
        }

        if email:
            payload["email"] = email
        if discord_id:
            payload["discord_id"] = discord_id

        response = requests.get(url, headers=headers, json=payload)
        return response.json()

    # ---------------- GROUP ---------------- #

    @commands.group(name="sellauth", invoke_without_command=True)
    async def sellauth(self, ctx):
        embed = discord.Embed(
            title="📦 SellAuth Commands",
            description="`.sellauth user <email | discord_id>`",
            color=discord.Color.blurple()
        )
        await ctx.send(embed=embed)

    # ---------------- USER ---------------- #

    @sellauth.command(name="user")
    async def user(self, ctx, value: str):

        msg = await ctx.send("🔄 Fetching customer...")

        try:
            if value.isdigit():
                data = self.fetch_customer(discord_id=value)
            else:
                data = self.fetch_customer(email=value)

            if data.get("total", 0) == 0:
                return await msg.edit(content="❌ Customer not found.", delete_after=5)

            customer = data["data"][0]

            embed = discord.Embed(
                title="🧾 SellAuth Customer Info",
                color=discord.Color.green()
            )

            embed.add_field(name="🆔 Customer ID", value=customer.get("id"), inline=True)
            embed.add_field(name="📧 Email", value=customer.get("email"), inline=True)
            embed.add_field(name="💰 Balance", value=f"${customer.get('balance')}", inline=True)

            embed.add_field(name="🛒 Total Orders", value=customer.get("total_completed"), inline=True)
            embed.add_field(name="💵 Total Spent (USD)", value=f"${customer.get('total_spent_usd')}", inline=True)
            embed.add_field(name="⏳ Last Order", value=customer.get("last_completed_at") or "Never", inline=True)

            embed.add_field(
                name="🎯 Affiliate Code",
                value=customer.get("affiliate_code") or "None",
                inline=True
            )

            embed.set_footer(text=f"Page {data.get('current_page')} • Total Results: {data.get('total')}")

            await msg.edit(content=None, embed=embed, delete_after=60)

        except Exception as e:
            await msg.edit(content=f"❌ API Error: {e}", delete_after=5)

async def setup(bot):
    await bot.add_cog(SellAuth(bot))
