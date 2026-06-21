import discord
import requests
import json
from discord.ext import commands

class SellAuthCoupons(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        with open("configs/sellauth.json") as f:
            config = json.load(f)

        self.api_key = config["SELLAUTH_API_KEY"]
        self.shop_id = config["SHOP_ID"]
        self.base_url = config["SELLAUTH_BASE_URL"]

    # ---------------- FETCH ALL COUPONS ---------------- #

    def fetch_coupons(self):
        url = f"{self.base_url}/shops/{self.shop_id}/coupons"
        headers = {"Authorization": f"Bearer {self.api_key}"}
        return requests.get(url, headers=headers).json()

    # ---------------- FETCH SINGLE COUPON ---------------- #

    def fetch_coupon(self, coupon_id):
        url = f"{self.base_url}/shops/{self.shop_id}/coupons/{coupon_id}"
        headers = {"Authorization": f"Bearer {self.api_key}"}
        return requests.get(url, headers=headers).json()

    # ---------------- LIST COUPONS ---------------- #

    @commands.command()
    async def coupons(self, ctx):

        msg = await ctx.send("🎟 Fetching coupons...")

        try:
            data = self.fetch_coupons()

            if data.get("total", 0) == 0:
                return await msg.edit(content="❌ No coupons found.", delete_after=5)

            embed = discord.Embed(
                title="🎟 SellAuth Coupons",
                color=discord.Color.blue()
            )

            for coupon in data.get("data", []):
                code = coupon.get("code", "Unknown")
                discount = coupon.get("discount", "0")
                ctype = coupon.get("type", "Unknown")
                uses = coupon.get("uses", 0)
                max_uses = coupon.get("max_uses", "Unlimited")

                discount_text = f"{discount}%" if ctype == "percentage" else f"${discount}"

                embed.add_field(
                    name=f"🎫 {code}",
                    value=(
                        f"ID: `{coupon.get('id')}`\n"
                        f"Type: `{ctype}`\n"
                        f"Discount: `{discount_text}`\n"
                        f"Uses: `{uses}/{max_uses}`"
                    ),
                    inline=False
                )

            embed.set_footer(text=f"Total Coupons: {data.get('total')}")
            await msg.edit(content=None, embed=embed, delete_after=60)

        except Exception as e:
            await msg.edit(content=f"❌ API Error: {e}", delete_after=5)

    # ---------------- SINGLE COUPON ---------------- #

    @commands.command()
    async def coupon(self, ctx, coupon_id):

        msg = await ctx.send("🔎 Fetching coupon...")

        try:
            data = self.fetch_coupon(coupon_id)

            if not data or "id" not in data:
                return await msg.edit(content="❌ Coupon not found.", delete_after=5)

            discount = data.get("discount", "0")
            ctype = data.get("type", "Unknown")
            discount_text = f"{discount}%" if ctype == "percentage" else f"${discount}"

            embed = discord.Embed(
                title=f"🎫 Coupon: {data.get('code')}",
                color=discord.Color.green()
            )

            embed.add_field(name="🆔 ID", value=data.get("id"), inline=True)
            embed.add_field(name="📊 Type", value=ctype, inline=True)
            embed.add_field(name="💸 Discount", value=discount_text, inline=True)

            embed.add_field(
                name="📦 Uses",
                value=f"{data.get('uses', 0)}/{data.get('max_uses') or 'Unlimited'}",
                inline=True
            )

            embed.add_field(
                name="🌍 Global",
                value="Yes" if data.get("global") else "No",
                inline=True
            )

            embed.add_field(
                name="📅 Expiration",
                value=data.get("expiration_date") or "No Expiry",
                inline=True
            )

            embed.add_field(
                name="🕒 Created At",
                value=data.get("created_at"),
                inline=False
            )

            await msg.edit(content=None, embed=embed, delete_after=18)

        except Exception as e:
            await msg.edit(content=f"❌ API Error: {e}", delete_after=5)

async def setup(bot):
    await bot.add_cog(SellAuthCoupons(bot))
