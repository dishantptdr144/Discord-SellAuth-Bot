import discord
from discord.ext import commands
import requests
import json

class SellAuthCheckout(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        with open("configs/sellauth.json") as f:
            config = json.load(f)

        self.api_key = config["SELLAUTH_API_KEY"]
        self.shop_id = config["SHOP_ID"]
        self.base_url = config["SELLAUTH_BASE_URL"]
        self.product_map = config["PRODUCT_MAP"]
        self.default_gateway = config["DEFAULT_GATEWAY"]
        self.default_payment_method_id = config["DEFAULT_PAYMENT_METHOD_ID"]

    def create_checkout(self, payload):
        url = f"{self.base_url}/shops/{self.shop_id}/checkout"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        return requests.post(url, headers=headers, json=payload).json()

    @commands.command()
    async def checkout(self, ctx, product_name: str, email: str, quantity: int = 1):
        """
        .checkout <productname> <email> <quantity(optional)>
        """

        product_name = product_name.lower()

        if product_name not in self.product_map:
            await ctx.send("❌ Invalid product name.", delete_after=5)
            return ctx.message.delete()
        
        product_data = self.product_map[product_name]
        product_id = product_data["product_id"]
        variant_id = product_data["variant_id"]

        msg = await ctx.send("🛒 Creating checkout...")

        try:
            payload = {
                "cart": [
                    {
                        "productId": product_id,
                        "variantId": variant_id,
                        "quantity": quantity
                    }
                ],
                "ip": "127.0.0.1",
                "country_code": "US",
                "user_agent": "DiscordBot",
                "asn": 0,
                "email": email,
                "discord_user_id": str(ctx.author.id),
                "discord_user_username": str(ctx.author),
                "coupon": None,
                "gateway": self.default_gateway,
                "payment_method_id": self.default_payment_method_id,
                "newsletter": False,
                "affiliate": None
            }

            data = self.create_checkout(payload)

            if not data.get("success"):
                return await msg.edit(content=f"❌ Checkout Failed:\n{data.get("message")}", delete_after=5)

            embed = discord.Embed(
                title="🧾 Checkout Created",
                color=discord.Color.green()
            )

            embed.add_field(name="🆔 Invoice ID", value=data.get("invoice_id"), inline=True)
            embed.add_field(name="🔗 Invoice URL", value=data.get("invoice_url"), inline=False)
            embed.add_field(name="💳 Payment URL", value=data.get("url"), inline=False)

            await msg.edit(content=None, embed=embed)

        except Exception as e:
            await msg.edit(content=f"❌ API Error: {e}")

async def setup(bot):
    await bot.add_cog(SellAuthCheckout(bot))
