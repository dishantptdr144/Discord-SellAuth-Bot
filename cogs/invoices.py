import discord
import requests
import json
from discord.ext import commands

class SellAuthInvoices(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        with open("configs/sellauth.json") as f:
            config = json.load(f)

        self.api_key = config["SELLAUTH_API_KEY"]
        self.shop_id = config["SHOP_ID"]
        self.base_url = config["SELLAUTH_BASE_URL"]

    # ---------------- FETCH INVOICE ---------------- #

    def fetch_invoice(self, invoice_id):
        url = f"{self.base_url}/shops/{self.shop_id}/invoices/{invoice_id}"
        headers = {"Authorization": f"Bearer {self.api_key}"}
        return requests.get(url, headers=headers).json()

    # ---------------- COMMAND ---------------- #

    @commands.command()
    async def invoice(self, ctx, invoice_id):

        msg = await ctx.send("🧾 Fetching invoice...")

        try:
            data = self.fetch_invoice(invoice_id)

            if not data or "id" not in data:
                return await msg.edit(content="❌ Invoice not found.", delete_after=5)

            embed = discord.Embed(
                title=f"🧾 Invoice #{data['id']}",
                color=discord.Color.orange()
            )

            embed.add_field(name="📧 Customer", value=data.get("email"), inline=True)
            embed.add_field(name="💰 Price", value=f"{data.get('price')} {data.get('currency')}", inline=True)
            embed.add_field(name="📦 Status", value=data.get("status"), inline=True)

            embed.add_field(
                name="💳 Payment Method",
                value=data.get("payment_method", {}).get("name", "Unknown"),
                inline=True
            )

            embed.add_field(
                name="⛓ Gateway",
                value=data.get("gateway"),
                inline=True
            )

            embed.add_field(
                name="🕒 Completed At",
                value=data.get("completed_at") or "Not Completed",
                inline=False
            )

            # Crypto Info
            if data.get("crypto_address"):
                embed.add_field(
                    name="💸 Crypto Payment",
                    value=(
                        f"Amount: `{data.get('crypto_amount')}`\n"
                        f"Address: `{data.get('crypto_address')}`"
                    ),
                    inline=False
                )

            # Coupon
            if data.get("coupon"):
                embed.add_field(
                    name="🎟 Coupon",
                    value=f"{data['coupon'].get('code')} ({data['coupon'].get('discount')}%)",
                    inline=True
                )

            # Items
            items_text = ""
            for item in data.get("items", []):
                product_name = item.get("product", {}).get("name", "Unknown")
                variant_name = item.get("variant", {}).get("name", "")
                total_price = item.get("total_price")
                delivered = item.get("delivered")

                items_text += (
                    f"**{product_name}** ({variant_name})\n"
                    f"Price: `{total_price}`\n"
                )

                if delivered:
                    items_text += f"Delivered: `{', '.join(delivered)}`\n"

                items_text += "\n"

            if items_text:
                embed.add_field(
                    name="🛍 Items",
                    value=items_text[:1024],  # Discord limit safety
                    inline=False
                )

            # Feedback
            if data.get("feedback"):
                fb = data["feedback"]
                embed.add_field(
                    name="⭐ Feedback",
                    value=f"Rating: {fb.get('rating')}/5\nMessage: {fb.get('message')}",
                    inline=False
                )

            embed.set_footer(text=f"Unique ID: {data.get('unique_id')}")

            await msg.edit(content=None, embed=embed, delete_after=18)

        except Exception as e:
            await msg.edit(content=f"❌ API Error: {e}", delete_after=5)

async def setup(bot):
    cog = SellAuthInvoices(bot)
    await bot.add_cog(cog)
