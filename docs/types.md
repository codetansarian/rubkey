# Types

Objects are thin snake_case views over the raw Bot API JSON. Every object keeps
the original payload in `.raw` and supports `.get("camel_case_key")` for
anything not covered by a property.

## Update

| Property | Meaning |
| --- | --- |
| `type` | `NewMessage`, `UpdatedMessage`, `RemovedMessage`, `StartedBot`, `StoppedBot`, `EventData` |
| `chat_id` | chat the event happened in |
| `new_message` | `Message` when type is `NewMessage` |
| `updated_message` | `Message` when type is `UpdatedMessage` |
| `removed_message_id` | deleted message id |
| `event_data` | `Event` object |
| `message` | new or updated message, whatever exists |
| `bot` | the bot instance |

Helpers: `is_new_message()`, `is_updated_message()`, `is_removed_message()`,
`is_started_bot()`, `is_stopped_bot()`, `is_event()`.

## Message

| Property | Meaning |
| --- | --- |
| `message_id` | id of the message |
| `text` | text content |
| `time` | send timestamp |
| `is_edited` | edit flag |
| `sender_type` | `User` or `Bot` |
| `sender_id` | sender guid |
| `aux_data` | `AuxData` (`start_id`, `button_id`) |
| `file` | `File` object |
| `reply_to_message_id` | replied message |
| `forwarded_from` | `ForwardedFrom` object |
| `forwarded_no_link` | fallback name of hidden forward source |
| `location` | `Location` object |
| `sticker` | `Sticker` object |
| `contact_message` | `ContactMessage` object |
| `poll` | `Poll` object |
| `chat_id` | filled from the update |
| `bot` | the bot instance |

Methods: `reply()`, `delete()`, `forward_to(chat_id)`, `ban_sender()`.

## InlineMessage

Arrives on inline keypad clicks.

| Property | Meaning |
| --- | --- |
| `chat_id` / `message_id` | the message owning the keypad |
| `sender_id` | who clicked |
| `text` | text submitted through textbox/picker buttons |
| `file` / `location` | submitted media or location |
| `aux_data` | `AuxData` with `button_id` |
| `button_id` | shortcut for `aux_data.button_id` |
| `bot` | the bot instance |

Methods: `reply()`, `edit_text()`, `edit_keypad(keypad)`.

## Chat

Returned by `get_chat` and present in chat objects.

| Property | Meaning |
| --- | --- |
| `chat_id` / `chat_type` | guid and type (`User`, `Group`, `Channel`) |
| `user_id`, `first_name`, `last_name` | private chats |
| `title` | groups and channels |
| `username` | when set |

## File

| Property | Meaning |
| --- | --- |
| `file_id` | permanent file id |
| `file_name` | original name |
| `size` | bytes |
| `mime` | mime type when provided |

## Other objects

| Object | Source | Key fields |
| --- | --- | --- |
| `BotInfo` | `get_me` | `bot_id`, `bot_title`, `username`, `description`, `start_message`, `share_url`, `avatar` |
| `Poll` | `message.poll` | `question`, `options`, `poll_status` |
| `PollStatus` | `poll.poll_status` | `state`, `selection_index`, `percent_vote_options`, `total_vote` |
| `Location` | `message.location` | `latitude`, `longitude` |
| `ContactMessage` | `message.contact_message` | `phone_number`, `first_name`, `last_name` |
| `Sticker` | `message.sticker` | `sticker_id`, `emoji_character`, `file` |
| `ForwardedFrom` | `message.forwarded_from` | `type_from`, `message_id`, `from_chat_id`, `from_sender_id` |
| `AuxData` | `message.aux_data` | `start_id`, `button_id` |
| `Event` | `update.event_data` | `type`, `access_list`, `join_type` |
| `BotCommand` | you create it | `command`, `description` |

## Enum values used by the Bot API

| Enum | Values |
| --- | --- |
| UpdateType | NewMessage, UpdatedMessage, RemovedMessage, StartedBot, StoppedBot, EventData |
| ChatType | User, Bot, Group, Channel |
| SenderType | User, Bot |
| ChatKeypadType | None, New, Remove |
| ButtonType | Simple, Selection, Calendar, NumberPicker, StringPicker, Location, CameraImage, CameraVideo, GalleryImage, GalleryVideo, File, Audio, RecordAudio, Textbox, Link, AskMyPhoneNumber, AskMyLocation, Barcode |
| FileType | File, Image, Voice, Video, Music, Gif |
| EndpointType | ReceiveUpdate, ReceiveInlineMessage, ReceiveQuery, GetSelectionItem, SearchSelectionItems |
| MetadataType | Bold, Italic, Mono, Underline, Strike, Spoiler, Link, MentionText, Pre, Quote |
| EventType | BotJoined, BotRemoved, BotPermissionsChanged |
| EventJoinType | Member, Admin |
| PollStatus | Open, Closed |
