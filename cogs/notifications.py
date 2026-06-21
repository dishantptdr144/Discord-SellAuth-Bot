import discord
from discord.ext import commands, tasks
import requests
import json

class SellAuthNotifications(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        with open("configs/sellauth.json") as f:
            config = json.load(f)

        self.api_key = config["SELLAUTH_API_KEY"]
        self.shop_id = config["SHOP_ID"]
        self.base_url = config["SELLAUTH_BASE_URL"]
        self.channel_id = config["NOTIFICATION_CHANNEL_ID"]

        self.seen_notifications = set()

        self.notification_loop.start()

    def cog_unload(self):
        self.notification_loop.cancel()

    # ---------------- FETCH NOTIFICATIONS ---------------- #

    def fetch_notifications(self):
        url = f"{self.base_url}/shops/{self.shop_id}/notifications/latest"
        headers = {"Authorization": f"Bearer {self.api_key}"}
        response = requests.get(url, headers=headers)
        # print(response.text)
        return response.json()

    # ---------------- LOOP ---------------- #

    @tasks.loop(seconds=30)
    async def notification_loop(self):
        await self.bot.wait_until_ready()

        channel = self.bot.get_channel(self.channel_id)
        if not channel:
            return

        try:
            data = self.fetch_notifications()

            for notif in data.get("notifications", []):

                notif_id = notif.get("id")

                # Skip already seen
                if notif_id in self.seen_notifications:
                    continue

                self.seen_notifications.add(notif_id)

                level = notif.get("level", "info")
                title = notif.get("title", "Notification")
                description = notif.get("description", "")
                link = notif.get("link", "")
                created = notif.get("created_at", "")

                # Color based on level
                color_map = {
                    "info": discord.Color.blue(),
                    "success": discord.Color.green(),
                    "warning": discord.Color.orange(),
                    "error": discord.Color.red()
                }

                embed = discord.Embed(
                    title=f"🔔 {title}",
                    description=description,
                    color=color_map.get(level, discord.Color.blurple())
                )

                if link:
                    embed.add_field(
                        name="🔗 Link",
                        value=f"https://mysellauth.com{link}",
                        inline=False
                    )

                embed.set_footer(text=f"{level.upper()} • {created}")

                # await channel.send(embed=embed)
            
            url = f"https://api.sellauth.com/v1/shops/{self.shop_id}/notifications/mark-as-read"
            headers = {
              "Authorization": f"Bearer {self.api_key}"
            }
            response = requests.request("POST", url, headers=headers)
            # print("Read Mark:", response.text)

        except Exception as e:
            print("Notification Error:", e)

    @notification_loop.before_loop
    async def before_loop(self):
        await self.bot.wait_until_ready()


async def setup(bot):
    await bot.add_cog(SellAuthNotifications(bot))
