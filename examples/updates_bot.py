from rubkey import Bot, filters

bot = Bot("YOUR_BOT_TOKEN")


@bot.on_message(filters.poll)
async def on_poll(message):
    poll = message.poll
    status = poll.poll_status
    await message.reply(
        f"poll: {poll.question}\ntotal votes: {status.total_vote}\nstate: {status.state}"
    )


@bot.on_message(filters.location)
async def on_location(message):
    await message.reply(f"you are at {message.location.latitude}, {message.location.longitude}")


@bot.on_message(filters.contact)
async def on_contact(message):
    await message.reply(f"thanks {message.contact_message.first_name}")


@bot.on_message(filters.sticker)
async def on_sticker(message):
    await message.reply(f"sticker id: {message.sticker.sticker_id}")


@bot.on_update(filters.updated_message)
async def on_edit(update):
    await bot.send_message(update.chat_id, f"message edited: {update.updated_message.text}")


@bot.on_update(filters.removed_message)
async def on_delete(update):
    await bot.send_message(update.chat_id, f"message {update.removed_message_id} was deleted")


@bot.on_update(filters.started_bot)
async def on_start(update):
    await bot.send_message(update.chat_id, "you started the bot")


@bot.on_update(filters.stopped_bot)
async def on_stop(update):
    await bot.send_message(update.chat_id, "you stopped the bot")


@bot.on_update(filters.event_data)
async def on_event(update):
    event = update.event_data
    await bot.send_message(update.chat_id, f"event: {event.type} ({event.join_type})")


bot.run()
