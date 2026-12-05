from rubkey import Bot, Metadata

bot = Bot("YOUR_BOT_TOKEN")


@bot.command("start")
async def start(message):
    md = Metadata("welcome to rubkey\nvisit our site\nthe hidden secret")
    md.bold("rubkey")
    md.link("our site", "https://github.com/codetansarian/rubkey")
    md.spoiler("hidden secret")
    await message.reply(md.text, metadata=md)


@bot.command("quote")
async def quote(message):
    md = Metadata("someone said:\nsimplicity is the final achievement")
    md.quote("simplicity is the final achievement")
    await message.reply(md.text, metadata=md)


@bot.command("edit")
async def edit(message):
    sent = await message.reply("loading...")
    md = Metadata("done in a blink")
    md.mono("done in a blink")
    await bot.edit_message_text(message.chat_id, sent["message_id"], md.text, metadata=md)


bot.run()
