from dotenv import load_dotenv
import discord
import os

# Loading environment variables
load_dotenv()

intents = discord.Intents.default()
intents.message_content = True # Ensures that your bot can read message content

client = discord.Client(intents=intents)

@client.event
async def on_ready():
    print(f'We have logged in as {client.user}')

@client.event
async def on_message(message):
    if message.author == client.user:
        return

    if message.content.startswith('$hello'):
        await message.channel.send('Hello!')

client.run(os.getenv('DISCORD_BOT_TOKEN'))