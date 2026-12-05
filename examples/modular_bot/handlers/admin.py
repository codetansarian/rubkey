from rubkey import Router, filters

router = Router("admin")

ADMIN_IDS = {"u0123456789"}

is_admin = filters.custom(lambda bot, update: update.message is not None and update.message.sender_id in ADMIN_IDS)


@router.on_message(is_admin & filters.command("ban"))
async def ban(message):
    parts = (message.text or "").split()
    if len(parts) < 2:
        await message.reply("usage: /ban user_id")
        return
    await message.bot.ban_chat_member(message.chat_id, parts[1])
    await message.reply(f"{parts[1]} banned")


@router.on_message(is_admin & filters.command("unban"))
async def unban(message):
    parts = (message.text or "").split()
    if len(parts) < 2:
        await message.reply("usage: /unban user_id")
        return
    await message.bot.unban_chat_member(message.chat_id, parts[1])
    await message.reply(f"{parts[1]} unbanned")


@router.on_message(is_admin & filters.command("purge"))
async def purge(message):
    await message.reply("purging is a demo action in this module")
