import hashlib
import os

from .console import api_error, invalid_token
from .errors import APIError, AuthError, InvalidInput, InvalidToken, NetworkError
from .http import AsyncHTTP, guess_mime
from .keypad import Keypad
from .metadata import Metadata
from .offset import OffsetEngine
from .types import BotCommand, BotInfo, Chat

apiBase = "https://botapi.rubika.ir/v3"

fileTypes = ("File", "Image", "Voice", "Video", "Music", "Gif")

defaultNames = {
    "Voice": "voice.ogg",
    "Music": "music.mp3",
    "Image": "image.jpg",
    "Video": "video.mp4",
    "Gif": "gif.mp4",
    "File": "file.bin",
}

endpointTypes = (
    "ReceiveUpdate",
    "ReceiveInlineMessage",
    "ReceiveQuery",
    "GetSelectionItem",
    "SearchSelectionItems",
)


def _clean(payload):
    return {k: v for k, v in payload.items() if v is not None}


def _keypad_dict(keypad):
    if keypad is None:
        return None
    if isinstance(keypad, dict):
        return keypad
    if isinstance(keypad, Keypad):
        return keypad.to_dict()
    raise InvalidInput("keypad must be a Keypad instance or a raw dict")


def _metadata_dict(metadata):
    if metadata is None:
        return None
    if isinstance(metadata, dict):
        return metadata
    if isinstance(metadata, Metadata):
        return metadata.to_dict()
    raise InvalidInput("metadata must be a Metadata instance or a raw dict")


def _normalize_offset(value):
    if value is None:
        return None
    value = str(value).strip()
    if not value or value in ("0", "None"):
        return None
    return value


def _normalize_limit(value, default=100, maximum=100):
    try:
        value = int(value)
    except (TypeError, ValueError):
        return default
    if value < 1:
        return 1
    if value > maximum:
        return maximum
    return value


def _normalize_file_type(file_type):
    if not file_type:
        return "File"
    ft = str(file_type).title()
    if ft == "Photo":
        ft = "Image"
    if ft == "Document":
        ft = "File"
    if ft not in fileTypes:
        raise InvalidInput(f"file_type must be one of {fileTypes}")
    return ft


def _file_name_for(path_or_name, file_type):
    name = os.path.basename(path_or_name or "")
    if not name:
        name = defaultNames.get(file_type, "file.bin")
    return name


class Bot:
    def __init__(self, token, offset_file=None, timeout=20, retries=3, poll_interval=0.4, drain_on_start=True):
        if not isinstance(token, str) or not token.strip():
            invalid_token()
            raise InvalidToken("token is empty")
        self.token = token.strip()
        self.base_url = f"{apiBase}/{self.token}"
        self.http = AsyncHTTP(timeout=timeout, retries=retries)
        self.uploader = AsyncHTTP(timeout=300, retries=retries)
        self.offset = OffsetEngine(offset_file, key=hashlib.sha256(self.token.encode()).hexdigest()[:16])
        self._me = None
        from .dispatcher import Dispatcher

        self.dispatcher = Dispatcher(self, poll_interval=poll_interval, drain_on_start=drain_on_start)

    def include_router(self, router):
        self.dispatcher.include_router(router)
        return self

    def on_message(self, filter_func=None):
        return self.dispatcher.on_message(filter_func)

    def command(self, name, prefix=True):
        if prefix:
            return self.dispatcher.command(name)
        from . import filters
        return self.dispatcher.on_message(filters.text(name))

    def on_private_message(self):
        from . import filters
        return self.dispatcher.on_message(filters.private)

    def on_group_message(self):
        from . import filters
        return self.dispatcher.on_message(filters.group)

    def on_channel_message(self):
        from . import filters
        return self.dispatcher.on_message(filters.channel)

    def on_update(self, filter_func=None):
        return self.dispatcher.on_update(filter_func)

    def on_inline(self, filter_func=None):
        return self.dispatcher.on_inline(filter_func)

    def on_button(self, button_id):
        return self.dispatcher.on_button(button_id)

    def on_startup(self, func):
        return self.dispatcher.on_startup(func)

    def on_shutdown(self, func):
        return self.dispatcher.on_shutdown(func)

    async def start(self):
        await self.dispatcher.start()

    def run(self):
        self.dispatcher.run()

    async def request(self, method, payload=None):
        url = f"{self.base_url}/{method}"
        try:
            result = await self.http.post_json(url, _clean(payload or {}))
        except NetworkError as e:
            api_error(method, "network", "-", str(e))
            raise
        status = result.get("status")
        if status != "OK":
            self._report(method, result)
            raise self._make_error(method, result)
        return result.get("data") or {}

    def _report(self, method, result):
        api_error(method, result.get("status"), result.get("status_det"), result.get("dev_message") or result.get("message"))

    def _make_error(self, method, result):
        status = str(result.get("status") or "")
        detail = str(result.get("status_det") or "")
        if "token" in status.lower() or "token" in detail.lower() or "auth" in status.lower():
            return AuthError(detail or status, method=method, status=status, detail=detail, data=result)
        return APIError(detail or status or "api error", method=method, status=status, detail=detail, data=result)

    async def get_me(self):
        data = await self.request("getMe")
        self._me = BotInfo(data.get("bot"))
        return self._me

    async def get_updates(self, offset_id=None, limit=100):
        payload = {"limit": _normalize_limit(limit)}
        offset_id = _normalize_offset(offset_id)
        if offset_id:
            payload["offset_id"] = offset_id
        data = await self.request("getUpdates", payload)
        return data.get("updates") or [], data.get("next_offset_id")

    async def send_message(
        self,
        chat_id,
        text=None,
        chat_keypad=None,
        chat_keypad_type=None,
        inline_keypad=None,
        disable_notification=False,
        reply_to_message_id=None,
        metadata=None,
    ):
        if chat_keypad is not None and chat_keypad_type is None:
            chat_keypad_type = "New"
        payload = {
            "chat_id": str(chat_id),
            "text": text,
            "chat_keypad": _keypad_dict(chat_keypad),
            "chat_keypad_type": chat_keypad_type,
            "inline_keypad": _keypad_dict(inline_keypad),
            "disable_notification": disable_notification,
            "reply_to_message_id": reply_to_message_id,
            "metadata": _metadata_dict(metadata),
        }
        return await self.request("sendMessage", payload)

    async def send_poll(self, chat_id, question, options, **kwargs):
        if not options or len(options) < 2:
            raise InvalidInput("a poll needs at least two options")
        payload = {"chat_id": str(chat_id), "question": question, "options": list(options)}
        payload.update(_clean(kwargs))
        return await self.request("sendPoll", payload)

    async def send_location(self, chat_id, latitude, longitude, **kwargs):
        payload = {"chat_id": str(chat_id), "latitude": str(latitude), "longitude": str(longitude)}
        payload.update(_clean(kwargs))
        return await self.request("sendLocation", payload)

    async def send_contact(self, chat_id, first_name, phone_number, last_name=None, **kwargs):
        payload = {
            "chat_id": str(chat_id),
            "first_name": first_name,
            "last_name": last_name,
            "phone_number": phone_number,
        }
        payload.update(_clean(kwargs))
        return await self.request("sendContact", payload)

    async def request_send_file(self, file_type="File"):
        return await self.request("requestSendFile", {"type": _normalize_file_type(file_type)})

    async def upload_file(self, file, file_name=None, file_type=None):
        ft = _normalize_file_type(file_type or self._guess_type(file))
        data = await self._read_file(file)
        name = _file_name_for(file_name or (file if isinstance(file, str) else None), ft)
        request = await self.request_send_file(ft)
        upload_url = request.get("upload_url")
        if not upload_url:
            raise InvalidInput("botapi did not return an upload_url")
        result = await self.uploader.upload(upload_url, data, name, guess_mime(name))
        if result.get("status") != "OK":
            self._report("upload", result)
            raise self._make_error("upload", result)
        return (result.get("data") or {}).get("file_id")

    async def send_file(self, chat_id, file_id, text=None, file_name=None, **kwargs):
        payload = {"chat_id": str(chat_id), "file_id": file_id, "text": text, "file_name": file_name}
        payload.update(_clean(kwargs))
        return await self.request("sendFile", payload)

    async def send_photo(self, chat_id, file, caption=None, file_name=None):
        fid = await self.upload_file(file, file_name=file_name, file_type="Image")
        return await self.send_file(chat_id, fid, text=caption)

    async def send_video(self, chat_id, file, caption=None, file_name=None):
        fid = await self.upload_file(file, file_name=file_name, file_type="Video")
        return await self.send_file(chat_id, fid, text=caption)

    async def send_voice(self, chat_id, file, caption=None, file_name=None):
        fid = await self.upload_file(file, file_name=file_name, file_type="Voice")
        return await self.send_file(chat_id, fid, text=caption)

    async def send_audio(self, chat_id, file, caption=None, file_name=None):
        fid = await self.upload_file(file, file_name=file_name, file_type="Music")
        return await self.send_file(chat_id, fid, text=caption)

    async def send_music(self, chat_id, file, caption=None, file_name=None):
        return await self.send_audio(chat_id, file, caption=caption, file_name=file_name)

    async def send_gif(self, chat_id, file, caption=None, file_name=None):
        fid = await self.upload_file(file, file_name=file_name, file_type="Gif")
        return await self.send_file(chat_id, fid, text=caption)

    async def send_document(self, chat_id, file, caption=None, file_name=None):
        fid = await self.upload_file(file, file_name=file_name, file_type="File")
        return await self.send_file(chat_id, fid, text=caption)

    async def get_file(self, file_id):
        return await self.request("getFile", {"file_id": file_id})

    async def forward_message(self, from_chat_id, to_chat_id, message_id, disable_notification=False):
        payload = {
            "from_chat_id": str(from_chat_id),
            "to_chat_id": str(to_chat_id),
            "message_id": message_id,
            "disable_notification": disable_notification,
        }
        return await self.request("forwardMessage", payload)

    async def edit_message_text(self, chat_id, message_id, text, metadata=None):
        payload = {
            "chat_id": str(chat_id),
            "message_id": message_id,
            "text": text,
            "metadata": _metadata_dict(metadata),
        }
        return await self.request("editMessageText", payload)

    async def edit_message_keypad(self, chat_id, message_id, inline_keypad):
        payload = {
            "chat_id": str(chat_id),
            "message_id": message_id,
            "inline_keypad": _keypad_dict(inline_keypad),
        }
        return await self.request("editMessageKeypad", payload)

    async def edit_chat_keypad(self, chat_id, chat_keypad=None, chat_keypad_type="New"):
        payload = {
            "chat_id": str(chat_id),
            "chat_keypad_type": chat_keypad_type,
            "chat_keypad": _keypad_dict(chat_keypad),
        }
        return await self.request("editChatKeypad", payload)

    async def remove_chat_keypad(self, chat_id):
        return await self.edit_chat_keypad(chat_id, chat_keypad_type="Remove")

    async def delete_message(self, chat_id, message_id):
        return await self.request("deleteMessage", {"chat_id": str(chat_id), "message_id": message_id})

    async def set_commands(self, bot_commands):
        commands = []
        for item in bot_commands:
            if isinstance(item, BotCommand):
                item = item.to_dict()
            elif isinstance(item, dict):
                item = dict(item)
            elif isinstance(item, (list, tuple)) and len(item) == 2:
                item = {"command": item[0], "description": item[1]}
            else:
                raise InvalidInput("commands must be BotCommand, dict or (command, description) pairs")
            item["command"] = str(item.get("command") or "").strip().lstrip("/")
            commands.append(item)
        return await self.request("setCommands", {"bot_commands": commands})

    async def update_bot_endpoints(self, url, endpoint_type="ReceiveUpdate"):
        if endpoint_type not in endpointTypes:
            raise InvalidInput(f"endpoint_type must be one of {endpointTypes}")
        return await self.request("updateBotEndpoints", {"url": url, "type": endpoint_type})

    async def get_chat(self, chat_id):
        data = await self.request("getChat", {"chat_id": str(chat_id)})
        return Chat(data.get("chat"))

    async def get_chat_member(self, chat_id, user_id):
        return await self.request("getChatMember", {"chat_id": str(chat_id), "user_id": user_id})

    async def check_join(self, chat_id, user_id):
        try:
            result = await self.http.post_json(
                f"{self.base_url}/getChatMember",
                {"chat_id": str(chat_id), "user_id": str(user_id)},
            )
        except Exception:
            return False
        if result.get("status") != "OK":
            return False
        member = (result.get("data") or {}).get("chat_member") or {}
        return member.get("status") in ("Member", "Admin", "Creator")

    async def ban_chat_member(self, chat_id, user_id):
        return await self.request("banChatMember", {"chat_id": str(chat_id), "user_id": user_id})

    async def unban_chat_member(self, chat_id, user_id):
        return await self.request("unbanChatMember", {"chat_id": str(chat_id), "user_id": user_id})

    async def close(self):
        await self.http.close()
        await self.uploader.close()
        self.offset.close()

    def _guess_type(self, file):
        if isinstance(file, str):
            ext = os.path.splitext(file)[1].lower()
            return {
                ".jpg": "Image",
                ".jpeg": "Image",
                ".png": "Image",
                ".gif": "Gif",
                ".webp": "Image",
                ".mp4": "Video",
                ".mkv": "Video",
                ".mp3": "Music",
                ".ogg": "Voice",
                ".wav": "Voice",
                ".m4a": "Voice",
            }.get(ext)
        return None

    async def _read_file(self, file):
        if isinstance(file, bytes):
            return file
        if isinstance(file, str):
            if file.startswith(("http://", "https://")):
                return await self.uploader.download(file)
            with open(file, "rb") as f:
                return f.read()
        raise InvalidInput("file must be a path, url or bytes")

    @property
    def me(self):
        return self._me

    @property
    def offset_id(self):
        value, _ = self.offset.load()
        return value
