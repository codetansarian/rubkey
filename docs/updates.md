# Updates and the offset engine

Receiving updates is the most important part of a bot framework. RubKey
implements it with a persistent, restart safe and duplicate safe offset engine.

## How rubika getUpdates works

The Bot API exposes:

| Field | Meaning |
| --- | --- |
| `offset_id` | opaque string cursor from the previous call |
| `limit` | how many updates to return per call |
| `updates` | list of update objects |
| `next_offset_id` | the cursor you must pass next time |

RubKey calls `getUpdates` in a loop, passes `next_offset_id` back and stores it
after every batch.

## The offset engine

```python
bot = Bot("TOKEN", offset_file="/path/state.db")
```

- the offset lives in sqlite (table `offsets`, keyed by a hash of your token)
- the current offset is also cached in memory so the hot polling loop never hits the disk
- after every successful batch the cursor is committed to disk
- a crash, a `ctrl+c` or a deploy restarts exactly where the bot left off
- on the very first run the bot drains the backlog once and starts from "now",
  so a fresh bot never replays old conversations

Disable draining if you want the backlog processed:

```python
bot = Bot("TOKEN", drain_on_start=False)
```

## Duplicate protection

The dispatcher remembers the last 5000 update fingerprints
(type + chat + message id). If rubika returns a batch twice - for example after
a reconnect - the second copy is dropped before any handler runs.

## Ordering

Updates of the same chat are processed in order. Message handlers are wrapped
in a per chat asyncio lock, so two updates of one chat never interleave, while
different chats run independently.

## Error behaviour in the loop

| Situation | What happens |
| --- | --- |
| Bot API returns an error status | the full error is printed to the terminal, the loop continues |
| network timeout / dns / http error | retried with exponential backoff (poll_interval, x2, capped at 8s) |
| token rejected | `AuthError` printed, polling stops cleanly |
| handler raises | error printed with the update, loop and other handlers keep running |

## Manual polling

You can drive the API yourself:

```python
updates, next_offset = await bot.get_updates(offset_id=None, limit=100)
for raw in updates:
    print(raw["type"], raw.get("chat_id"))
```

## Update types

| Type | Meaning | Access |
| --- | --- | --- |
| `NewMessage` | new message or chat keypad press | `update.new_message` |
| `UpdatedMessage` | message edited | `update.updated_message` |
| `RemovedMessage` | message deleted | `update.removed_message_id` |
| `StartedBot` | user pressed start | `update.chat_id` |
| `StoppedBot` | user stopped the bot | `update.chat_id` |
| `EventData` | join/leave/permission events | `update.event_data` |

Helpers: `update.is_new_message()`, `update.message` (new or updated),
`update.type`.

## Inline messages

Inline keypad clicks arrive as a separate `inline_message` payload:

```python
@bot.on_button("buy")
async def buy(inline):
    await inline.reply(f"buying with button {inline.aux_data.button_id}")
```

Inline objects also expose `.edit_text()` and `.edit_keypad()` to update the
message the button belongs to.
