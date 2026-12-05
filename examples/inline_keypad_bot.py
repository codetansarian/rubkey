from rubkey import Bot, Button, Keypad, Row

bot = Bot("YOUR_BOT_TOKEN")


@bot.command("start")
async def start(message):
    pad = Keypad(
        Row(Button("up", "Count +1"), Button("down", "Count -1")),
        Row(Button.string_picker("color", "Pick color", items=["red", "green", "blue"])),
        Row(Button.number_picker("qty", "Quantity", min_value=1, max_value=99, default_value=1)),
    )
    sent = await bot.send_message(message.chat_id, "counter panel", inline_keypad=pad)
    message_id = sent["message_id"]
    await bot.edit_message_text(message.chat_id, message_id, "counter: 0")


@bot.on_button("up")
async def up(inline):
    await inline.edit_text("count +1 pressed")


@bot.on_button("down")
async def down(inline):
    await inline.edit_text("count -1 pressed")


@bot.on_button("color")
async def color(inline):
    await inline.reply(f"you picked: {inline.text}")


@bot.on_button("qty")
async def qty(inline):
    await inline.reply(f"quantity: {inline.text}")


bot.run()
