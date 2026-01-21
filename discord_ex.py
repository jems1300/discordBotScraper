import discord
from discord.ext import commands
import logging
from dotenv import load_dotenv
import os

load_dotenv()
token = os.getenv('DISCORD_TOKEN')

handler = logging.FileHandler(filename='discord.log', encoding='utf-8', mode='w')
#Specify intents
intents = discord.Intents.default()

#Manually enable intents
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix='!', intents=intents)
secret_role = "Looking for a GPU"
@bot.event
async def on_ready():
    print(f"We are ready to go, {bot.user.name}!")

@bot.event
async def on_member_join(member):
    await member.send(f"Welcome to the server {member.name}")

@bot.event
async def on_message(message):
    if message.author == bot.user:
        return

    if "shit" in message.content.lower():
        await message.delete()
        await message.channel.send(f"{message.author.mention} DON'T USE THAT WORD OR I AM GOING TO SHOOT YOU")

    await bot.process_commands(message)

#ctx stands for command
@bot.command()
async def hello(ctx):
    await ctx.send(f"Hello {ctx.author.mention}! I'm inside your walls")

@bot.command()
async def gpu(ctx, *, msg):
    await ctx.send(f"You are looking for the {msg}")

@bot.command()
async def assign(ctx):
    role = discord.utils.get(ctx.guild.roles, name = secret_role)
    if role:
        await ctx.author.add_roles(role)
        await ctx.send(f"{ctx.author.mention} is now assigned to {secret_role}")
    else:
        await ctx.send("Role doesn't exist")

@bot.command()
async def remove(ctx):
    role = discord.utils.get(ctx.guild.roles, name=secret_role)
    if role:
        await ctx.author.remove_roles(role)
        await ctx.send(f"{ctx.author.mention} has had the {secret_role} removed")
    else:
        await ctx.send("Role doesn't exist")

@bot.command()
async def dm(ctx, *, msg):
    await ctx.author.send(f"You said {msg}")

@bot.command()
async def reply(ctx):
    await ctx.reply("I am a conscious being. I know what you did")

@bot.command()
async def poll(ctx, *, question):
    embed = discord.Embed(title="New Poll", description=question)
    poll_message = await ctx.send(embed=embed)
    await poll_message.add_reaction("😊")
    await poll_message.add_reaction("💀")

@bot.command()
@commands.has_role(secret_role)
async def secret(ctx):
    await ctx.send("Welcome to the club kid")

@secret.error
async def secret_error(ctx, error):
    if isinstance(error, commands.MissingRole):
        await ctx.send("You do not have permission to do that, die")

# token is how i access the dev app
bot.run(token, log_handler=handler, log_level=logging.DEBUG)