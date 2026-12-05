# Keypads

Rubika supports two keypad families:

- chat keypad - the reply keyboard at the bottom of the screen
- inline keypad - buttons attached under one message

## Chat keypad

```python
from rubkey import Bot, Button, Keypad, Row

bot = Bot("TOKEN")

menu = Keypad(
    Row(Button("products", "Products"), Button("orders", "My orders")),
    Row(Button("support", "Support")),
)


@bot.command("start")
async def start(message):
    await bot.edit_chat_keypad(message.chat_id, menu)
    await message.reply("menu opened")
```

Remove it again:

```python
await bot.remove_chat_keypad(message.chat_id)
```

Chat presses arrive as normal `NewMessage` updates where `message.text` is the
button text and `message.aux_data.button_id` is the button id:

```python
@bot.on_message(filters.button("products"))
async def products(message):
    await message.reply("catalog")
```

`Keypad` options: `resize_keyboard=True`, `one_time_keyboard=False`.

## Inline keypad

```python
@bot.command("panel")
async def panel(message):
    pad = Keypad(Row(Button("up", "+1"), Button("down", "-1")))
    sent = await bot.send_message(message.chat_id, "counter", inline_keypad=pad)
```

Clicks arrive as inline payloads:

```python
@bot.on_button("up")
async def up(inline):
    await inline.edit_text("pressed +1")
```

Update an existing inline keypad:

```python
await bot.edit_message_keypad(chat_id, message_id, new_pad)
```

## Advanced button types

Rubika buttons cover far more than plain text. Every builder returns a normal
`Button`, so they mix freely inside a `Row`:

```python
Row(
    Button.selection("pick", "Choose one", items=["red", "green", "blue"], multi_select=False),
    Button.string_picker("food", "Pick a food", items=["pizza", "burger"]),
)
```

| Builder | Purpose |
| --- | --- |
| `Button(id, text)` | simple text button |
| `Button.link(id, text, url)` | opens a link |
| `Button.selection(id, text, items=...)` | selectable list, `multi_select`, `columns` |
| `Button.calendar(id, text, calendar_type="DatePersian", min_year=..., max_year=...)` | date picker |
| `Button.number_picker(id, text, min_value, max_value, default_value)` | number picker |
| `Button.string_picker(id, text, items=[...], default_value=...)` | string picker |
| `Button.textbox(id, text, multi_line=False, numeric=False, placeholder=...)` | text input |
| `Button.location(id, text, latitude, longitude, picker=True)` | location input |

Extra rubika fields can always be passed as keyword arguments:

```python
Button("cam", "Camera", type="CameraImage")
```

## Raw dicts are accepted

Wherever a keypad is expected you can pass the raw Bot API dict instead of a
builder object:

```python
await bot.send_message(chat_id, "raw", inline_keypad={
    "rows": [{"buttons": [{"id": "1", "type": "Simple", "button_text": "ok"}]}]
})
```

## Where keypads are allowed

Chat keypads and inline keypads are only valid in private chats with the bot.
Groups and channels reject keypads with an `INVALID_INPUT` Bot API error - the
library prints that error and raises `APIError`.
