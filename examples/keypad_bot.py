from rubkey import Bot, Button, Keypad, Row

bot = Bot("YOUR_BOT_TOKEN")

main_menu = Keypad(
    Row(Button("products", "Products"), Button("orders", "My orders")),
    Row(Button("support", "Support")),
)


@bot.command("start")
async def start(message):
    await bot.edit_chat_keypad(message.chat_id, main_menu)
    await message.reply("menu opened, use the keyboard below")


@bot.on_message()
async def fallback(message):
    text = message.text or ""
    if text == "Products":
        await message.reply("product catalog goes here")
    elif text == "My orders":
        await message.reply("no orders yet")
    elif text == "Support":
        await message.reply("write your issue, admins will answer")
    elif text == "/close":
        await bot.remove_chat_keypad(message.chat_id)
        await message.reply("menu closed")


bot.run()
