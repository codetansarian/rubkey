from rubkey import Bot

bot = Bot("YOUR_BOT_TOKEN")


@bot.on_message()
async def echo(message):
    await message.reply(message.text)


bot.run()
