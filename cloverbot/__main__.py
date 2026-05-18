import logging
from datetime import datetime

import discord

from . import bot
from .config import TOKEN, TARGET


log = logging.getLogger('discord.cloverbot')
log.setLevel(logging.INFO)


@bot.event
async def on_ready():
    log.info("%s has connected to Discord!", bot.user)

    prefetch_channels = [tc for guild in bot.guilds for tc in guild.text_channels]
    log.info(
        "Prefetching 100 messages for %s channels in %s guilds.",
        len(prefetch_channels),
        len(bot.guilds),
    )
    for channel in prefetch_channels:
        try:
            async for msg in channel.history(limit=100):
                bot._connection._messages.append(msg)
        except Exception:
            log.info("Ignoring failure prefetching channel history", exc_info=True)


@bot.event
async def on_message_edit(before, after):
    """nb: message must be cached or event does not fire"""
    if before.author.id == bot.user.id:
        return

    # ignore if content didn't change (e.g. embed)
    if before.content == after.content:
        return

    embed = discord.Embed(
        title=f"Message edited in #{before.channel.name}",
        url=before.jump_url,
        description=f"**Before:** {before.content}\n**+After:** {after.content}",
        color=discord.Color.blurple(),
        timestamp=after.edited_at,
    ).set_author(
        name=before.author.name,
        icon_url=before.author.display_avatar.url,
    ).set_footer(
        text=f"User ID: {before.author.id}",
    )

    await post_embed(before.guild, embed)


@bot.event
async def on_message_delete(message):
    """nb: message must be cached or event does not fire"""
    embed = discord.Embed(
        title=f"Message deleted in #{message.channel.name}",
        description=f"{message.content}\n\nMessage ID: {message.id}",
        color=discord.Color.red(),
        timestamp=datetime.now(),
    ).set_author(
        name=message.author.name,
        icon_url=message.author.display_avatar.url,
    ).set_footer(
        text=f"User ID: {message.author.id}",
    )

    await post_embed(message.guild, embed)


async def post_embed(guild, embed):
    await guild.get_channel(TARGET).send(embed=embed)


bot.run(TOKEN)

