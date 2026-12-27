# Filters

Filters decide which handler processes an update. They combine with `&`, `|`
and `~`:

```python
@bot.on_message(filters.command("ban") & filters.group & ~filters.private)
async def ban(message):
    ...
```

## Message filters

| Filter | Matches |
| --- | --- |
| `filters.text("hi")` | exact text, `exact=False` for substring |
| `filters.contains("price")` | substring match |
| `filters.command("start")` | `/start`, prefix configurable with `prefix=` |
| `filters.text("start")` | exact text `start` without the `/` |
| `filters.starts_with("/app")` | text starting with a prefix |
| `filters.regex(r"\d+")` | regex on the text |
| `filters.private` | private chat |
| `filters.group` | group chat |
| `filters.channel` | channel chat |
| `filters.chat_type("User")` | explicit chat type |
| `filters.chat_id("g0abc")` | one specific chat |
| `filters.sender("u0abc")` | one specific sender |
| `filters.has_file` | any attached file |
| `filters.sticker` | sticker messages |
| `filters.poll` | poll messages |
| `filters.location` | location messages |
| `filters.contact` | contact messages |
| `filters.button("id")` | chat or inline keypad button with that id |
| `filters.start_id("promo")` | user entered through a bot link with `?st=promo` |

## Update type filters

Used with `@bot.on_update(...)`:

| Filter | Matches |
| --- | --- |
| `filters.new_message` | `NewMessage` |
| `filters.updated_message` | `UpdatedMessage` |
| `filters.removed_message` | `RemovedMessage` |
| `filters.started_bot` | `StartedBot` |
| `filters.stopped_bot` | `StoppedBot` |
| `filters.event_data` | `EventData` |

## Custom filters

Any async or sync callable works with `filters.custom`:

```python
def long_message(bot, update):
    msg = update.message
    return msg is not None and len(msg.text or "") > 100

@bot.on_message(filters.custom(long_message) & filters.private)
async def long(message):
    await message.reply("that was long")
```

Raw callables (not wrapped in `filters.custom`) are accepted too:

```python
def only_users(bot, update):
    return str(update.chat_id).startswith("b0")

@bot.on_message(only_users)
async def users_only(message):
    ...
```

## Async custom filters

```python
async def is_member(bot, update):
    info = await bot.get_chat_member(update.chat_id, update.message.sender_id)
    return info.get("status") == "Member"

@bot.on_message(filters.custom(is_member))
async def members(message):
    ...
```

## Combining

```python
free_text = ~filters.command("anything") & filters.private
shop_flow = filters.button("buy") | filters.text("buy now")

@bot.on_message(free_text & shop_flow)
async def combined(message):
    ...
```

A crashed filter prints a warning and behaves as a non-match, so one broken
filter never takes the whole bot down.
