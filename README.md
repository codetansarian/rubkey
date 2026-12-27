<p align="center">
  <img src="logo_library.png" alt="RubKey logo" width="200">
</p>

<h1 align="center">RubKey</h1>

[![Rubkey](https://img.shields.io/badge/Rubkey-GitHub-181717?style=for-the-badge&logo=github)](https://github.com/codetansarian/rubkey)
[![PyPI](https://img.shields.io/badge/Rubkey-PyPI-3775A9?style=for-the-badge&logo=pypi&logoColor=white)](https://pypi.org/project/rubkey/)
[![Examples](https://img.shields.io/badge/Examples-GitHub-181717?style=for-the-badge&logo=github)](https://github.com/codetansarian/rubika-bot-examples)
[![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)

A fast, modular and fully asynchronous python library for the Rubika Bot API.

## Features

- Full async/await support on top of aiohttp
- Every official Bot API method
- Modular Router system for small bots and huge multi file projects
- Bot API errors are printed to the terminal in a readable format
- Works the same for tiny scripts and heavy production bots

## Installation

```bash
pip install rubkey
```

## Quick start

```python
from rubkey import Bot

bot = Bot("YOUR_BOT_TOKEN")


@bot.command("start")
async def start(message):
    await message.reply("hello from rubkey")


bot.run()
```

When the bot starts you will see:

```
Documentation & Source Code:
https://github.com/codetansarian/rubkey
Please wait...
RubKey bot run...
```

## Documentation

All guides live inside the `docs` folder:

| File | Topic |
| --- | --- |
| docs/updates.md | polling and the offset engine |
| docs/handlers.md | routers, modular bots, startup hooks |
| docs/filters.md | every filter and combinations |
| docs/keypads.md | chat keypads and inline keypads |
| docs/metadata.md | bold, italic, link, mention and more |
| docs/files.md | upload and download files |
| docs/methods.md | complete Bot API method reference |
| docs/types.md | update, message, chat and other models |
| docs/errors.md | error handling and bot api errors |
| docs/webhook.md | webhook mode with update_bot_endpoints |

Examples live inside the `examples` folder.
More examples are available in the examples repository:

https://github.com/codetansarian/rubika-bot-examples
