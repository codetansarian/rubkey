from rubkey import Button, Keypad, Router, Row

router = Router("shop")

catalog = {
    "shirt": "150k",
    "mug": "80k",
    "sticker": "20k",
}

menu = Keypad(
    Row(Button("list", "Catalog"), Button("cart", "Cart")),
    Row(Button("pay", "Checkout")),
)


@router.command("shop")
async def open_shop(message):
    await message.bot.edit_chat_keypad(message.chat_id, menu)
    await message.reply("shop opened")


@router.on_message()
async def buttons(message):
    text = message.text or ""
    if text == "Catalog":
        items = "\n".join(f"{name}: {price}" for name, price in catalog.items())
        await message.reply(items)
    elif text == "Cart":
        await message.reply("your cart is empty")
    elif text == "Checkout":
        await message.reply("payment demo - nothing to pay yet")
