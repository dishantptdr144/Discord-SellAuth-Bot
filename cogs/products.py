import discord
import requests
import json
from discord.ext import commands

class SellAuthProducts(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        with open("configs/sellauth.json") as f:
            config = json.load(f)

        self.api_key = config["SELLAUTH_API_KEY"]
        self.shop_id = config["SHOP_ID"]
        self.base_url = config["SELLAUTH_BASE_URL"]

    # ---------------- FETCH PRODUCTS ---------------- #

    def fetch_products(self):
        url = f"{self.base_url}/shops/{self.shop_id}/products"

        headers = {
            "Authorization": f"Bearer {self.api_key}"
        }

        payload = {
            "page": 1,
            "perPage": 20
        }

        response = requests.get(url, headers=headers, json=payload)
        return response.json()

    # ---------------- COMMAND ---------------- #

    @commands.command()
    async def products(self, ctx):

        msg = await ctx.send("🛒 Fetching products...")

        try:
            data = self.fetch_products()
            if data.get("total", 0) == 0:
                return await msg.edit(content="❌ No products found.", delete_after=5)

            embed = discord.Embed(
                title="🛍 SellAuth Products",
                color=discord.Color.green()
            )

            for product in data["data"]:

                product_name = product.get("name", "Unknown")
                sold = product.get("products_sold", 0)
                stock_count = product.get("stock_count", "Unlimited")
                currency = product.get("currency", "USD")

                category_data = product.get("category") or {}
                group_data = product.get("group") or {}
                
                category = category_data.get("name", "None")
                group = group_data.get("name", "None")

                # Variant info
                variant_text = ""
                variants = product.get("variants", [])

                for v in variants:
                    variant_name = v.get("name", "Variant")
                    price = v.get("price", "0")
                    stock = v.get("stock", "Unlimited")

                    variant_text += (
                        f"• **{variant_name}**\n"
                        f"   Price: `{price} {currency}`\n"
                        f"   Stock: `{stock}`\n"
                    )

                embed.add_field(
                    name=f"📦 {product_name}",
                    value=(
                        f"{variant_text}\n"
                        f"Sold: `{sold}`\n"
                        f"Stock Count: `{stock_count}`\n"
                        f"Category: `{category}`\n"
                        f"Group: `{group}`"
                    ),
                    inline=False
                )

            embed.set_footer(text=f"Total Products: {data.get('total')}")

            await msg.edit(content=None, embed=embed)

        except Exception as e:
            await msg.edit(content=f"❌ API Error: {e}", delete_after=5)

async def setup(bot):
    cog = SellAuthProducts(bot)
    await bot.add_cog(cog)
