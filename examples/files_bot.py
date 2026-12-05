from rubkey import Bot, filters

bot = Bot("YOUR_BOT_TOKEN")


@bot.command("photo")
async def send_photo(message):
    await bot.send_photo(message.chat_id, "photo.jpg", caption="here is the photo")


@bot.command("doc")
async def send_doc(message):
    await bot.send_document(message.chat_id, "report.pdf", caption="monthly report")


@bot.on_message(filters.has_file)
async def on_file(message):
    file = message.file
    info = await bot.get_file(file.file_id)
    await message.reply(f"got your file: {file.file_name} ({file.size} bytes)\n{info['download_url']}")


@bot.on_message(filters.sticker)
async def on_sticker(message):
    await message.reply(f"nice sticker: {message.sticker.emoji_character}")


bot.run()
