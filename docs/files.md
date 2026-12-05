# Files

## How the Bot API uploads work

Rubika's Bot API uploads files in two steps:

1. `requestSendFile` with a file type returns an `upload_url`
2. the raw bytes are POSTed to that url as multipart field `file` and the
   response contains the permanent `file_id`
3. `sendFile` delivers the `file_id` to a chat

RubKey wraps all three steps in one call.

## One call upload and send

```python
await bot.send_photo(chat_id, "photo.jpg", caption="check this out")
await bot.send_video(chat_id, "clip.mp4")
await bot.send_voice(chat_id, "note.ogg")
await bot.send_audio(chat_id, "song.mp3")
await bot.send_gif(chat_id, "dance.mp4")
await bot.send_document(chat_id, "report.pdf", caption="q3 report")
```

The file argument can be:

- a local path: `"photo.jpg"`
- raw bytes: `open("photo.jpg", "rb").read()`
- an https url: `"https://example.com/photo.jpg"`

## Two step upload

```python
file_id = await bot.upload_file("photo.jpg")
await bot.send_file(chat_id, file_id, text="here")
```

`upload_file` accepts an explicit type:

```python
file_id = await bot.upload_file(data, file_name="pic.png", file_type="Image")
```

Valid file types: `File`, `Image`, `Voice`, `Video`, `Music`, `Gif`.
The photo/document style aliases map to `Image` and `File` automatically and
the extension of the filename is respected.

## File type limits from the Bot API

| Type | Limit |
| --- | --- |
| File | 50 MB |
| Image | 10 MB, jpg/gif/png/webp |
| Voice | short mp3 message |
| Video | 50 MB, mp4 |
| Music | mp3 |
| Gif | mp4 without sound |

## Downloading files

```python
info = await bot.get_file(file_id)
url = info["download_url"]
```

Then download it with your tool of choice, for example:

```python
data = await bot.uploader.download(url)
```

## Files inside incoming messages

```python
@bot.on_message(filters.has_file)
async def got_file(message):
    file = message.file
    info = await bot.get_file(file.file_id)
    await message.reply(f"{file.file_name} -> {info['download_url']}")
```

## Forwarding

```python
await bot.forward_message(from_chat_id, to_chat_id, message_id)
```
