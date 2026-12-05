from rubkey import Bot

bot = Bot("YOUR_BOT_TOKEN")


@bot.command("start")
async def start(message):
    await message.reply("welcome, use /help to see what i can do")


@bot.command("help")
async def help(message):
    await message.reply("commands:\n/start - welcome message\n/about - about this bot")


@bot.command("about")
async def about(message):
    me = await bot.get_me()
    await message.reply(f"i am {me.bot_title}\nhttps://github.com/codetansarian/rubkey")


bot.run()
