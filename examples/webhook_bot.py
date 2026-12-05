from aiohttp import web

from rubkey import Bot

bot = Bot("YOUR_BOT_TOKEN")


@bot.command("start")
async def start(message):
    await message.reply("hello over webhook")


async def rubika_hook(request):
    body = await request.json()
    await bot.dispatcher.handle_webhook(body)
    return web.json_response({"ok": True})


async def on_startup(app):
    await bot.update_bot_endpoints("https://your-server.com/rubika-hook", "ReceiveUpdate")


app = web.Application()
app.router.add_post("/rubika-hook", rubika_hook)
app.on_startup.append(on_startup)

if __name__ == "__main__":
    web.run_app(app, port=8080)
