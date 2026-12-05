# Quick start

## Get a token

1. Open `BotFather` inside Rubika and create a bot.
2. Copy the token it gives you.

The token looks like a long random string and every Bot API call is authenticated
with it. Never commit real tokens to git and never share them in public chats.

## Install

```bash
pip install rubkey
```

or from source:

```bash
git clone https://github.com/codetansarian/rubkey.git
cd rubkey
pip install .
```

## Minimal echo bot

```python
from rubkey import Bot

bot = Bot("YOUR_BOT_TOKEN")


@bot.on_message()
async def echo(message):
    await message.reply(message.text)


bot.run()
```

Run it:

```bash
python echo_bot.py
```

## What happens on start

- the documentation link prints first
- the bot calls `getMe` to validate the token, an invalid or empty token stops the bot with `Invalid token`
- on the very first run old updates are drained so the bot starts from "now"
- `RubKey bot run...` appears and the polling loop begins

## Token hygiene

`Bot` accepts the token as the first argument. Read it from an environment
variable in real projects:

```python
import os

from rubkey import Bot

bot = Bot(os.environ["RUBIKA_TOKEN"])
```

If the token is empty the constructor raises `InvalidToken` immediately. If the
token is wrong, the first `getMe` fails, the terminal shows the reason and the
bot stops cleanly.

## Blocking and async entry points

```python
bot.run()
```

is a blocking call. Inside an existing asyncio application use:

```python
await bot.start()
```

and stop it with `bot.dispatcher.stop()`.

## Where the offset is stored

The dispatcher keeps its offset in a small sqlite file next to your script
(`.rubkey.db` by default). Change the location with:

```python
bot = Bot("YOUR_BOT_TOKEN", offset_file="/var/lib/mybot/state.db")
```

See docs/updates.md for the full offset engine behaviour.
