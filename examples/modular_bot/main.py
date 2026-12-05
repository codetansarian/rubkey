from rubkey import Bot, Keypad, Row, Button

from handlers.basic import router as basic
from handlers.admin import router as admin
from handlers.shop import router as shop

bot = Bot("YOUR_BOT_TOKEN")


@bot.on_startup
async def boot(bot):
    me = await bot.get_me()
    print(f"rubkey modular bot is up as {me.bot_title}")


@bot.on_shutdown
async def bye(bot):
    print("see you soon")


bot.include_router(basic)
bot.include_router(admin)
bot.include_router(shop)

bot.run()
