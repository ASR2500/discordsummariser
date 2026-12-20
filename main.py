import discord
from dotenv import load_dotenv
import os
import logging
from typing import Literal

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
@discord.app_commands.describe(
    mode="Choose duration (in hours) or messages (by count)",
    amount="Enter the number of hours or messages (minimum 1)",
)
async def summ(
    interaction: discord.Interaction,
    mode: Literal["duration", "messages"],
    amount: discord.app_commands.Range[int, 1],
):
    await interaction.response.send_message(
        f"Mode: {mode} · Amount: {amount}. Summaries are coming soon."
    )


client.run(os.getenv("BOT_TOKEN"), log_handler=handler)  


# someone does /summ <duration/no of messages> <number> message/hours
# Get to choose a timeslice also as second feature

