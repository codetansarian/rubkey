# Handlers and modular bots

## Handler kinds

| Decorator | Receives | Use for |
| --- | --- | --- |
| `@bot.on_message()` | `message` | text, media, polls, chat keypad presses |
| `@bot.command("name")` | `message` | `/name` commands in private and group chats |
| `@bot.command("name", prefix=False)` | `message` | commands without the `/` prefix |
| `@bot.on_private_message()` | `message` | private chats only, no filters import needed |
| `@bot.on_group_message()` | `message` | group chats only, no filters import needed |
| `@bot.on_channel_message()` | `message` | channel chats only, no filters import needed |
| `@bot.on_update()` | `update` | edits, deletions, started/stopped, events |
| `@bot.on_inline()` / `@bot.on_button("id")` | `inline` | inline keypad clicks |
| `@bot.on_startup` | `bot` | warm up caches, load state |
| `@bot.on_shutdown` | `bot` | flush state, close connections |

Handlers are async by convention. Plain sync functions work too - the dispatcher
detects them automatically.

```python
@bot.on_message()
async def greet(message):
    await message.reply(f"hi {message.sender_id}")

@bot.on_private_message()
async def private_only(message):
    await message.reply("this is a private chat")

@bot.command("ping", prefix=False)
async def ping(message):
    await message.reply("pong without slash")

@bot.on_update(filters.removed_message)
async def deleted(update):
    print("removed:", update.removed_message_id)
```

## First matching handler wins

Message handlers are checked in registration order and the first filter that
passes runs. That gives you a priority ordering for free - register specific
handlers before generic ones.

## The bot object inside handlers

Every `message`, `update` and `inline` object carries `.bot`, so modular files
never need to import your main file:

```python
@router.on_message()
async def whoami(message):
    me = await message.bot.get_me()
    await message.reply(me.bot_title)
```

## Message shortcuts

```python
await message.reply("text")
await message.delete()
await message.forward_to(other_chat_id)
await message.ban_sender()
```

## Inline shortcuts

```python
await inline.reply("text")
await inline.edit_text("new caption")
await inline.edit_keypad(new_keypad)
```

## Routers and modular projects

Split a big bot into modules. Each module owns a `Router`:

`handlers/basic.py`

```python
from rubkey import Router

router = Router("basic")


@router.command("start")
async def start(message):
    await message.reply("welcome")
```

`handlers/admin.py`

```python
from rubkey import Router, filters

router = Router("admin")

is_admin = filters.custom(lambda bot, update: update.message.sender_id in ADMIN_IDS)


@router.on_message(is_admin & filters.command("ban"))
async def ban(message):
    await message.bot.ban_chat_member(message.chat_id, message.text.split()[1])
```

`main.py`

```python
from rubkey import Bot
from handlers.basic import router as basic
from handlers.admin import router as admin

bot = Bot("TOKEN")
bot.include_router(basic)
bot.include_router(admin)
bot.run()
```

Routers can also nest: `parent.include_router(child)`.

## Hooks

```python
@bot.on_startup
async def boot(bot):
    await bot.get_me()
    print("ready")

@bot.on_shutdown
async def bye(bot):
    print("bye")
```

## Stopping handlers

Raise `StopHandler` (from `rubkey.errors`) inside a handler to stop further
processing of the current update without killing the bot.

## Webhook mode

The dispatcher can process a webhook payload directly, see docs/webhook.md.
