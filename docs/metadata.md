# Metadata (text formatting)

Rubika formats text through metadata parts: a type, a start index and a length,
all measured in UTF-16 code units (emoji count as 2). The `Metadata` builder
handles the counting for you.

## Basic usage

```python
from rubkey import Metadata

md = Metadata("welcome to rubkey\nvisit our docs")
md.bold("rubkey")
md.link("our docs", "https://github.com/codetansarian/rubkey")

await bot.send_message(chat_id, md.text, metadata=md)
```

`find()` locates a substring and converts it to the UTF-16 offsets the API
expects, so you always format by text, never by hand counted indexes.

## Available formatters

| Method | Bot API type |
| --- | --- |
| `md.bold(...)` | Bold |
| `md.italic(...)` | Italic |
| `md.underline(...)` | Underline |
| `md.strike(...)` | Strike |
| `md.mono(...)` | Mono |
| `md.spoiler(...)` | Spoiler |
| `md.quote(...)` | Quote |
| `md.pre(..., language="python")` | Pre |
| `md.link(..., url)` | Link |
| `md.mention(..., user_id)` | MentionText (group chats only) |

## By index instead of by text

```python
md = Metadata("hello world")
md.bold(0, 5)
```

## Editing keeps formatting

```python
sent = await bot.send_message(chat_id, md.text, metadata=md)
await bot.edit_message_text(chat_id, sent["message_id"], "new text", metadata=md2)
```

## Raw form

```python
await bot.send_message(chat_id, "bold text", metadata={
    "meta_data_parts": [{"type": "Bold", "from_index": 0, "length": 9}]
})
```

## Limits and rules from the Bot API

- at most 30 parts per message
- `from_index + length` must not exceed the UTF-16 length of the text
- emoji characters have length 2
- Bold/Italic/Underline/Strike have no visible effect on emoji
- MentionText only works in group chats
- one invalid part rejects the whole request with an `INVALID_INPUT` error
