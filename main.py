import discord
from dotenv import load_dotenv
import os
import logging

load_dotenv()

handler = logging.FileHandler(filename="discord.log", encoding="utf-8", mode="w")

intents = discord.Intents.default()
intents.message_content = True

client = discord.Client(intents=intents)


@client.event
async def on_ready():
    return print(f"Registration complete on ID: {client.user}")

@client.event
async def on_message(message):

    if message.author == client.user:
        return

    if message.content.startswith("$hi"):
        await message.channel.send("Hello")

client.run(os.getenv("BOT_TOKEN"), log_handler=handler)    