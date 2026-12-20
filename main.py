import discord
from datetime import timedelta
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
    amount="Enter 1–72 hours or 1–1000 messages",
)
async def summ(
    interaction: discord.Interaction,
    mode: Literal["duration", "messages"],
    amount: discord.app_commands.Range[int, 1, 1000],
):
    channel = interaction.channel
    if not isinstance(channel, discord.abc.Messageable):
        await interaction.response.send_message("This channel has no message history.", ephemeral=True)
        return
    limit, unit = (72, "hours") if mode == "duration" else (1000, "messages")
    if not 1 <= amount <= limit:
        await interaction.response.send_message(
            f"Enter between 1 and {limit:,} {unit}.", ephemeral=True
        )
        return

    await interaction.response.defer(thinking=True)
    after = None
    if mode == "duration":
        # A window longer than the channel's lifetime includes its entire history.
        age = interaction.created_at - discord.utils.snowflake_time(channel.id)
        if amount * 3600 < age.total_seconds():
            after = interaction.created_at - timedelta(hours=amount)

    try:
        messages = []
        async for message in channel.history(
            limit=None, before=interaction, after=after, oldest_first=False
        ):
            if message.author.id == interaction.client.user.id:
                continue
            body = "\n".join(filter(None, [message.content, *(a.url for a in message.attachments)]))
            messages.append(f"{message.author.display_name}: {body or '[No text]'}")
            if mode == "messages" and len(messages) == amount:
                break
    except discord.Forbidden:
        await interaction.delete_original_response()
        await interaction.followup.send("I can't read this channel's history.", ephemeral=True)
        return
    except discord.HTTPException:
        await interaction.delete_original_response()
        await interaction.followup.send("Couldn't fetch messages. Please try again.", ephemeral=True)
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

