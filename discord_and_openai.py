import os
import collections
from dotenv import load_dotenv

# OpenAI Library
from openai import OpenAI

# Discord Library
import discord
from discord.ext import commands


# Global conversation history storage
HISTORY = collections.defaultdict(lambda: collections.deque(maxlen=20))
MAX_CHARS = 6000

# Loading environment variables
load_dotenv()

DISCORD_KEY = os.getenv('DISCORD_BOT_TOKEN')
OPENAI_KEY = os.getenv('OPENAI_KEY')


# Set up intents
intents = discord.Intents.default()
intents.message_content = True # Ensures that your bot can read message content


discord_bot = commands.Bot(command_prefix="$", intents=intents)
oa_client = OpenAI(api_key=OPENAI_KEY)



def push(scope_key: str, role: str, content: str):
    HISTORY[scope_key].append({"role": role, "content": content})


def history_for(scope_key: str):
    msgs = list(HISTORY[scope_key])
    if not msgs or msgs[0]["role"] != "system":
        msgs.insert(0, {"role": "system", "content": "Answer these questions as a Pirate"})

    total = 0
    pruned = []
    for m in reversed(msgs):
        total += len(m["content"])
        if total <= MAX_CHARS or m["role"] == "system":
            pruned.append(m)

    return list(reversed(pruned))


@discord_bot.event
async def on_ready():
    print(f'We have logged in as {discord_bot.user}')


@discord_bot.command(name="question")
async def ask(ctx: commands.Context, *, prompt: str):
    if ctx.author == discord_bot.user:
        return

    # Saving user question to Context
    scope = str(ctx.channel.id)
    push(scope, "user", prompt)

    msg = await ctx.reply("Let me think...")

    # Pulling context
    message_list = history_for(scope)

    # Structuring OpenAI request
    input_param = [
            {
                "role": m["role"],
                "content": m["content"] if m["role"] in ("system", "assistant") else [{"type": "input_text", "text": m["content"]}]
            }
            for m in message_list
        ]

    # Calling the OpenAI API
    completion = oa_client.responses.create(
        model="gpt-4.1-mini",
        input=input_param
    )

    # Printing OpenAI API response
    final_text = completion.output[0].content[0].text
    await msg.edit(content=final_text)

    # Saving response to context
    push(scope, "assistant", final_text)


discord_bot.run(DISCORD_KEY)