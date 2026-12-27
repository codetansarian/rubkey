# RubKey

RubKey is a fully asynchronous python library for the official Rubika Bot API.
It is designed for small scripts and huge multi module projects at the same time.

- Developer: Codetansarian
- Documentation: https://github.com/codetansarian/rubkey
- Official Bot API docs: https://rubika.ir/botapi

RubKey talks only to `https://botapi.rubika.ir/v3`.

## Feature overview

| Feature | What you get |
| --- | --- |
| Full async/await | aiohttp based client with connection pooling and retries |
| Complete Bot API | every documented method: messages, polls, keypads, files, admins, commands, endpoints |
| Chat helpers | `check_join`, `get_chat`, `ban_chat_member`, `unban_chat_member` and more |
| Offset engine | persistent sqlite offset storage, drain on first run, dedup, exponential backoff |
| Modular routers | split any bot into modules and include them in any order |
| Filters | composable with `&`, `|`, `~` and a `filters.custom` escape hatch |
| Chat-type shortcuts | `on_private_message()`, `on_group_message()`, `on_channel_message()` without importing filters |
| Command prefixes | `bot.command("name")` uses `/`, `bot.command("name", prefix=False)` works without `/` |
| Builders | Keypad, Row, Button, Metadata with pythonic helpers |
| Error reporter | every Bot API error is printed to the terminal with method, status and detail |
| Friendly objects | Message, Update, InlineMessage with `.reply()`, `.delete()`, `.bot` and more |

## Installation

```bash
pip install rubkey
```

python 3.8+ is required. 

## Your first bot

```python
from rubkey import Bot

bot = Bot("YOUR_BOT_TOKEN")


@bot.command("start")
async def start(message):
    await message.reply("hello from rubkey")


bot.run()
```

On start the terminal shows:

```
Documentation & Source Code:
https://github.com/codetansarian/rubkey
Please wait...
RubKey bot run...
```

## Library map

| Module | Purpose |
| --- | --- |
| `rubkey.client` | the `Bot` class and all Bot API methods |
| `rubkey.dispatcher` | polling loop, offset handling, handler dispatch |
| `rubkey.router` | `Router` for modular bots |
| `rubkey.filters` | composable filters |
| `rubkey.types` | Update, Message, InlineMessage, Chat, File and friends |
| `rubkey.keypad` | Keypad, Row, Button builders |
| `rubkey.metadata` | text formatting builder |
| `rubkey.offset` | persistent offset storage |
| `rubkey.http` | aiohttp session with retry and backoff |
| `rubkey.errors` | exception hierarchy |
| `rubkey.console` | colored terminal output |

## Where to go next

2. docs/updates.md - how polling and the offset engine work
3. docs/handlers.md - routers, modular projects, hooks
4. docs/methods.md - the complete method reference
