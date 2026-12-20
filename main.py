import discord
from io import BytesIO
from dotenv import load_dotenv
import os
import logging
from typing import Literal

load_dotenv()

handler = logging.FileHandler(filename="discord.log", encoding="utf-8", mode="w")


class SummClient(discord.Client):
    async def setup_hook(self):
        await tree.sync()


intents = discord.Intents.default()
intents.message_content = True
client = SummClient(intents=intents)
tree = discord.app_commands.CommandTree(client)


@client.event
async def on_ready():
    return print(f"Registration complete on ID: {client.user}")


@tree.command(name="summ", description="Summarise recent messages")
@discord.app_commands.describe(
    mode="Choose duration (in hours) or messages (by count)",
    amount="Enter hours (minimum 1) or messages (1–1000)",
)
async def summ(
    interaction: discord.Interaction,
    mode: Literal["duration", "messages"],
    amount: discord.app_commands.Range[int, 1],
):
    if mode == "duration":
        await interaction.response.send_message("Duration mode is coming soon.", ephemeral=True)
        return

    channel = interaction.channel
    if not isinstance(channel, discord.abc.Messageable):
        await interaction.response.send_message("This channel has no message history.", ephemeral=True)
        return
    if amount > 1000:
        await interaction.response.send_message("Request up to 1,000 messages at a time.", ephemeral=True)
        return

    await interaction.response.defer(ephemeral=True, thinking=True)
    try:
        messages = []
        async for message in channel.history(limit=None, before=interaction, oldest_first=False):
            if message.author.id == interaction.client.user.id:
                continue
            body = "\n".join(filter(None, [message.content, *(a.url for a in message.attachments)]))
            messages.append(f"{message.author.display_name}: {body or '[No text]'}")
            if len(messages) == amount:
                break
    except discord.Forbidden:
        await interaction.edit_original_response(content="I can't read this channel's history.")
        return
    except discord.HTTPException:
        await interaction.edit_original_response(content="Couldn't fetch messages. Please try again.")
        return

    transcript = "\n".join(reversed(messages))
    if len(transcript) > 2000:
        file = discord.File(BytesIO(transcript.encode("utf-8")), filename="messages.txt")
        await interaction.edit_original_response(attachments=[file])
    else:
        await interaction.edit_original_response(
            content=transcript or "No messages found.",
            allowed_mentions=discord.AllowedMentions.none(),
        )


client.run(os.getenv("BOT_TOKEN"), log_handler=handler)  


# someone does /summ <duration/no of messages> <number> message/hours
# Get to choose a timeslice also as second feature

