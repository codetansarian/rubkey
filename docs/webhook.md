# Webhook mode

Polling is the default, but the Bot API can also push updates to your own
https endpoint through `updateBotEndpoints`. RubKey registers the endpoint and
feeds incoming payloads straight into your handlers.

## Register the endpoint

```python
await bot.update_bot_endpoints("https://your-server.com/rubika-hook", "ReceiveUpdate")
```

Endpoint types: `ReceiveUpdate`, `ReceiveInlineMessage`,
`ReceiveQuery`, `GetSelectionItem`, `SearchSelectionItems`.

## Process a payload

`dispatcher.handle_webhook(body)` accepts the exact JSON the Bot API posts and
routes it through every registered handler:

```python
from aiohttp import web

from rubkey import Bot

bot = Bot("TOKEN")


@bot.command("start")
async def start(message):
    await message.reply("hello over webhook")


async def rubika_hook(request):
    body = await request.json()
    await bot.dispatcher.handle_webhook(body)
    return web.json_response({"ok": True})


app = web.Application()
app.router.add_post("/rubika-hook", rubika_hook)
web.run_app(app, port=8080)
```

Webhook payloads carry the same shapes as polling:

- `{"update": {...}}` for message events
- `{"inline_message": {...}}` for inline keypad clicks

`handle_webhook` builds the same typed objects and runs the same filters, so a
bot can switch between polling and webhook without touching handlers.

## Polling and webhook together

Do not run both at once for the same bot - rubika would deliver every update
twice. Pick one delivery mode per bot.

## Server requirements

- a public https url with a valid certificate
- enough concurrent workers for your traffic; handlers run inside your web
  framework's event loop
- return any 2xx response quickly, slow answers make rubika retry the delivery
