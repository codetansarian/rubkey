# Complete Bot API method reference

Every official Rubika Bot API method, as implemented by `rubkey.client.Bot`.
All methods are `async` and return the `data` object of the Bot API response.
Errors raise `APIError` (see docs/errors.md) and are printed to the terminal.

Base endpoint: `https://botapi.rubika.ir/v3/{token}/{method}`

## Identity

### get_me

No input. Returns a `BotInfo` with `bot_id`, `bot_title`, `username`,
`description`, `start_message`, `share_url`, `avatar`.

```python
me = await bot.get_me()
print(me.bot_id, me.username)
```

## Updates

### get_updates

| Param | Type | Notes |
| --- | --- | --- |
| offset_id | string, optional | cursor from the previous `next_offset_id` |
| limit | int | records per call |

Returns `(updates, next_offset_id)`.

```python
updates, next_offset = await bot.get_updates(offset_id=None, limit=100)
```

## Messaging

### send_message

| Param | Type | Notes |
| --- | --- | --- |
| chat_id | string | target chat |
| text | string, optional | message text |
| chat_keypad | Keypad/dict, optional | reply keyboard |
| chat_keypad_type | string, optional | auto set to `New` when a keypad is given |
| inline_keypad | Keypad/dict, optional | buttons under the message |
| disable_notification | bool | silent message |
| reply_to_message_id | string | reply target |
| metadata | Metadata/dict, optional | text formatting |

Returns `{"message_id": ...}`.

```python
sent = await bot.send_message(chat_id, "hello", reply_to_message_id=mid)
```

### send_poll

| Param | Type |
| --- | --- |
| chat_id | string |
| question | string |
| options | list of strings (2+) |

```python
await bot.send_poll(chat_id, "tea or coffee?", ["tea", "coffee"])
```

### send_location

| Param | Type |
| --- | --- |
| chat_id | string |
| latitude | string |
| longitude | string |

```python
await bot.send_location(chat_id, "35.759", "51.403")
```

### send_contact

| Param | Type |
| --- | --- |
| chat_id | string |
| first_name | string |
| phone_number | string |
| last_name | string, optional |

```python
await bot.send_contact(chat_id, "Support", "09120000000", last_name="Team")
```

### forward_message

| Param | Type |
| --- | --- |
| from_chat_id | string |
| to_chat_id | string |
| message_id | string |
| disable_notification | bool, optional |

```python
await bot.forward_message(src, dst, mid)
```

### edit_message_text

| Param | Type |
| --- | --- |
| chat_id | string |
| message_id | string |
| text | string |
| metadata | Metadata/dict, optional |

```python
await bot.edit_message_text(chat_id, mid, "new text")
```

### delete_message

| Param | Type |
| --- | --- |
| chat_id | string |
| message_id | string |

```python
await bot.delete_message(chat_id, mid)
```

## Files

### request_send_file

| Param | Type | Notes |
| --- | --- | --- |
| file_type | string | `File`, `Image`, `Voice`, `Video`, `Music`, `Gif` |

Returns the raw data with `upload_url`.

```python
request = await bot.request_send_file("Image")
```

### upload_file

One call for `requestSendFile` + multipart upload + `file_id` extraction.

| Param | Type | Notes |
| --- | --- | --- |
| file | path / bytes / https url | the payload |
| file_name | string, optional | override the filename |
| file_type | string, optional | guessed from the extension when omitted |

```python
file_id = await bot.upload_file("photo.jpg")
```

### send_file

| Param | Type | Notes |
| --- | --- | --- |
| chat_id | string | |
| file_id | string | from upload |
| text | string, optional | caption |
| file_name | string, optional | display name |

```python
await bot.send_file(chat_id, file_id, text="caption")
```

Sugar helpers built on upload + send_file: `send_photo`, `send_video`,
`send_voice`, `send_audio`, `send_music`, `send_gif`, `send_document`.

### get_file

| Param | Type |
| --- | --- |
| file_id | string |

Returns file data including `download_url`.

```python
info = await bot.get_file(file_id)
```

## Keypads

### edit_message_keypad

Replaces the inline keypad of a bot message.

| Param | Type |
| --- | --- |
| chat_id | string |
| message_id | string |
| inline_keypad | Keypad/dict |

```python
await bot.edit_message_keypad(chat_id, mid, pad)
```

### edit_chat_keypad

| Param | Type | Notes |
| --- | --- | --- |
| chat_id | string | |
| chat_keypad | Keypad/dict | ignored when removing |
| chat_keypad_type | string | `New` or `Remove` |

```python
await bot.edit_chat_keypad(chat_id, menu, "New")
await bot.edit_chat_keypad(chat_id, chat_keypad_type="Remove")
```

`remove_chat_keypad(chat_id)` is the short form of the second call.

## Chat info

### get_chat

| Param | Type |
| --- | --- |
| chat_id | string |

Returns a `Chat` object (`chat_type`, `title`, `username`, ...).

```python
chat = await bot.get_chat(chat_id)
print(chat.chat_type, chat.title)
```

### get_chat_member

| Param | Type |
| --- | --- |
| chat_id | string |
| user_id | string |

```python
info = await bot.request("getChatMember", {"chat_id": chat_id, "user_id": user_id})
```

### check_join

Checks whether a user is a member of a group or channel. Accepts both a GUID
(c0..., g0...) and an @username, and returns True for regular members,
admins and the creator. Bot API errors are swallowed, so a non member simply
returns False instead of raising.

Param Type Notes
chat_id string channel/group GUID or @username
user_id string user guid


## Member management

### ban_chat_member / unban_chat_member

| Param | Type |
| --- | --- |
| chat_id | string |
| user_id | string |

```python
await bot.ban_chat_member(chat_id, user_id)
await bot.unban_chat_member(chat_id, user_id)
```

## Bot configuration

### set_commands

Accepts `BotCommand` objects, dicts or `(command, description)` tuples.

```python
await bot.set_commands([
    ("start", "start the bot"),
    ("help", "show help"),
])
```

### update_bot_endpoints

Registers a webhook endpoint.

| Param | Type | Notes |
| --- | --- | --- |
| url | string | https endpoint |
| endpoint_type | string | `ReceiveUpdate`, `ReceiveInlineMessage`, `ReceiveQuery`, `GetSelectionItem`, `SearchSelectionItems` |

```python
await bot.update_bot_endpoints("https://example.com/hook", "ReceiveUpdate")
```

## Raw escape hatch

Any method not covered above can be called directly:

```python
data = await bot.request("sendMessage", {"chat_id": chat_id, "text": "raw"})
```
