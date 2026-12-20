import discord
from dotenv import load_dotenv
import os
import logging

load_dotenv()

handler = logging.FileHandler(filename="discord.log", encoding="utf-8", mode="w")


class SummClient(discord.Client):
    async def setup_hook(self):
        await tree.sync()


client = SummClient(intents=discord.Intents.default())
tree = discord.app_commands.CommandTree(client)


@client.event
async def on_ready():
    return print(f"Registration complete on ID: {client.user}")


@tree.command(name="summ", description="Summarise recent messages")
async def summ(interaction: discord.Interaction):
    await interaction.response.send_message("Summaries are coming soon.")


client.run(os.getenv("BOT_TOKEN"), log_handler=handler)  


# someone does /summ <duration/no of messages> <number> message/hours
# Get to choose a timeslice also as second feature

