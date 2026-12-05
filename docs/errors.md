# Error handling

## Exception hierarchy

```
RubKeyError
├── NetworkError        timeouts, http failures, upload/download errors
├── APIError            botapi answered with a non OK status
│   └── AuthError       token rejected or unauthorized
├── InvalidToken        empty or malformed token passed to Bot()
├── InvalidInput        bad argument on the client side
└── HandlerError        router misuse
```

`StopHandler` (separate exception) stops the current update inside a handler.

## Bot API errors are shown in the terminal

Every non OK response is printed before the exception is raised:

```
  rubika botapi error
  method   : sendMessage
  status   : INVALID_INPUT
  message  : The chat_keypad and inline_keypad fields are only valid in chats with the user
```

The `message` line shows the `dev_message` the Bot API sends back and only
appears when rubika provides one. The same happens for network failures:

```
  rubika botapi error
  method   : getUpdates
  status   : network
  detail   : -
  message  : request failed: ...
```

## Catching errors

```python
from rubkey.errors import APIError, AuthError, NetworkError, InvalidInput

try:
    await bot.send_message(chat_id, "hi")
except AuthError:
    print("token is wrong")
except NetworkError:
    print("network is down, retry later")
except APIError as e:
    print("botapi said:", e.status, e.detail, "on", e.method)
except InvalidInput as e:
    print("my mistake:", e)
```

`APIError` attributes: `method`, `status`, `detail`, `data` (the full response).

## Inside the polling loop

- Bot API errors: printed, loop continues
- network errors: printed, retried with exponential backoff
- handler exceptions: printed with the update, other handlers keep running
- token rejection: printed, polling stops cleanly

A broken handler can never crash the bot.

## Graceful stop

```python
bot.dispatcher.stop()
```

or press `ctrl+c` - shutdown hooks run and the offset is already persisted.

## Common statuses

| Status | Meaning |
| --- | --- |
| `OK` | success |
| `INVALID_INPUT` | bad parameters, wrong keypad shape, channel restrictions |
| `INVALID_ACCESS_TOKEN` | wrong or revoked token, raised as `AuthError` |
| `ERROR` | generic server side failure |
