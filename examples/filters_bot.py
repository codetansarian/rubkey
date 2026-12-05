from rubkey import Bot, filters

bot = Bot("YOUR_BOT_TOKEN")

ADMIN_ID = "u0123456789"


@bot.on_message(filters.text("hello"))
async def hello(message):
    await message.reply("hello there")


@bot.on_message(filters.command("secret") & filters.sender(ADMIN_ID))
async def secret(message):
    await message.reply("admins only command")


@bot.on_message(filters.private & filters.regex(r"price"))
async def price(message):
    await message.reply("all plans are free")


@bot.on_message((filters.group | filters.channel) & filters.text("announce", exact=False))
async def announce(message):
    await message.reply("announcement seen in a group or channel")


@bot.on_message(~filters.command("x"))
async def other(message):
    pass


@bot.on_message(filters.custom(lambda b, u: u.chat_id == "u0special"))
async def special(message):
    await message.reply("this handler only runs for one special chat")


bot.run()
