from rubkey import Router, filters

router = Router("basic")


@router.on_startup
async def setup(bot):
    print("basic module loaded")


@router.command("start")
async def start(message):
    await message.reply("welcome to the modular rubkey demo")


@router.command("help")
async def help(message):
    await message.reply(
        "commands:\n"
        "/start - greeting\n"
        "/time - server time\n"
        "/stats - bot stats\n"
        "admin commands live in the admin module"
    )


@router.on_message(filters.command("time"))
async def time_command(message):
    import time

    await message.reply(f"server time: {time.strftime('%H:%M:%S')}")


@router.on_message(filters.command("stats"))
async def stats(message):
    me = await message.bot.get_me()
    await message.reply(f"bot id: {me.bot_id}")
