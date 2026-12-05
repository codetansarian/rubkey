from .errors import StopHandler


class RubikObject:
    def __init__(self, raw=None):
        self.raw = raw if isinstance(raw, dict) else {}

    def get(self, key, default=None):
        return self.raw.get(key, default)

    def __repr__(self):
        return f"{self.__class__.__name__}({self.raw})"


class File(RubikObject):
    @property
    def file_id(self):
        return self.raw.get("file_id")

    @property
    def file_name(self):
        return self.raw.get("file_name")

    @property
    def size(self):
        return self.raw.get("size")

    @property
    def mime(self):
        return self.raw.get("mime")


class BotInfo(RubikObject):
    @property
    def bot_id(self):
        return self.raw.get("bot_id")

    @property
    def bot_title(self):
        return self.raw.get("bot_title")

    @property
    def description(self):
        return self.raw.get("description")

    @property
    def username(self):
        return self.raw.get("username")

    @property
    def start_message(self):
        return self.raw.get("start_message")

    @property
    def share_url(self):
        return self.raw.get("share_url")

    @property
    def avatar(self):
        data = self.raw.get("avatar")
        return File(data) if isinstance(data, dict) else None


class Chat(RubikObject):
    @property
    def chat_id(self):
        return self.raw.get("chat_id")

    @property
    def chat_type(self):
        return self.raw.get("chat_type")

    @property
    def user_id(self):
        return self.raw.get("user_id")

    @property
    def first_name(self):
        return self.raw.get("first_name")

    @property
    def last_name(self):
        return self.raw.get("last_name")

    @property
    def title(self):
        return self.raw.get("title")

    @property
    def username(self):
        return self.raw.get("username")


class AuxData(RubikObject):
    @property
    def start_id(self):
        return self.raw.get("start_id")

    @property
    def button_id(self):
        return self.raw.get("button_id")


class Location(RubikObject):
    @property
    def longitude(self):
        return self.raw.get("longitude")

    @property
    def latitude(self):
        return self.raw.get("latitude")


class Sticker(RubikObject):
    @property
    def sticker_id(self):
        return self.raw.get("sticker_id")

    @property
    def emoji_character(self):
        return self.raw.get("emoji_character")

    @property
    def file(self):
        return File(self.raw.get("file"))


class ContactMessage(RubikObject):
    @property
    def phone_number(self):
        return self.raw.get("phone_number")

    @property
    def first_name(self):
        return self.raw.get("first_name")

    @property
    def last_name(self):
        return self.raw.get("last_name")


class PollStatus(RubikObject):
    @property
    def state(self):
        return self.raw.get("state")

    @property
    def selection_index(self):
        return self.raw.get("selection_index", -1)

    @property
    def percent_vote_options(self):
        return self.raw.get("percent_vote_options", [])

    @property
    def total_vote(self):
        return self.raw.get("total_vote", 0)


class Poll(RubikObject):
    @property
    def question(self):
        return self.raw.get("question")

    @property
    def options(self):
        return self.raw.get("options", [])

    @property
    def poll_status(self):
        return PollStatus(self.raw.get("poll_status"))


class ForwardedFrom(RubikObject):
    @property
    def type_from(self):
        return self.raw.get("type_from")

    @property
    def message_id(self):
        return self.raw.get("message_id")

    @property
    def from_chat_id(self):
        return self.raw.get("from_chat_id")

    @property
    def from_sender_id(self):
        return self.raw.get("from_sender_id")


class Message(RubikObject):
    def __init__(self, raw=None):
        super().__init__(raw)
        self.bot = None
        self._chat_id = None

    @property
    def message_id(self):
        return self.raw.get("message_id")

    @property
    def text(self):
        return self.raw.get("text")

    @property
    def time(self):
        return self.raw.get("time")

    @property
    def is_edited(self):
        return self.raw.get("is_edited", False)

    @property
    def sender_type(self):
        return self.raw.get("sender_type")

    @property
    def sender_id(self):
        return self.raw.get("sender_id")

    @property
    def aux_data(self):
        return AuxData(self.raw.get("aux_data"))

    @property
    def file(self):
        return File(self.raw.get("file"))

    @property
    def reply_to_message_id(self):
        return self.raw.get("reply_to_message_id")

    @property
    def forwarded_from(self):
        data = self.raw.get("forwarded_from")
        return ForwardedFrom(data) if isinstance(data, dict) else None

    @property
    def forwarded_no_link(self):
        return self.raw.get("forwarded_no_link")

    @property
    def location(self):
        data = self.raw.get("location")
        return Location(data) if isinstance(data, dict) else None

    @property
    def sticker(self):
        data = self.raw.get("sticker")
        return Sticker(data) if isinstance(data, dict) else None

    @property
    def contact_message(self):
        data = self.raw.get("contact_message")
        return ContactMessage(data) if isinstance(data, dict) else None

    @property
    def poll(self):
        data = self.raw.get("poll")
        return Poll(data) if isinstance(data, dict) else None

    @property
    def chat_id(self):
        return self._chat_id

    async def reply(self, text=None, **kwargs):
        return await self.bot.send_message(self.chat_id, text, reply_to_message_id=self.message_id, **kwargs)

    async def delete(self):
        return await self.bot.delete_message(self.chat_id, self.message_id)

    async def forward_to(self, chat_id):
        return await self.bot.forward_message(self.chat_id, chat_id, self.message_id)

    async def ban_sender(self):
        return await self.bot.ban_chat_member(self.chat_id, self.sender_id)


class Event(RubikObject):
    @property
    def type(self):
        return self.raw.get("type")

    @property
    def access_list(self):
        return self.raw.get("access_list")

    @property
    def join_type(self):
        return self.raw.get("join_type")


class Update(RubikObject):
    NEW_MESSAGE = "NewMessage"
    UPDATED_MESSAGE = "UpdatedMessage"
    REMOVED_MESSAGE = "RemovedMessage"
    STARTED_BOT = "StartedBot"
    STOPPED_BOT = "StoppedBot"
    EVENT_DATA = "EventData"

    def __init__(self, raw=None, bot=None):
        super().__init__(raw)
        self.bot = bot

    @property
    def type(self):
        return self.raw.get("type")

    @property
    def chat_id(self):
        return self.raw.get("chat_id")

    @property
    def new_message(self):
        data = self.raw.get("new_message")
        if isinstance(data, dict):
            msg = Message(data)
            msg.bot = self.bot
            msg._chat_id = self.chat_id
            return msg
        return None

    @property
    def updated_message(self):
        data = self.raw.get("updated_message")
        if isinstance(data, dict):
            msg = Message(data)
            msg.bot = self.bot
            msg._chat_id = self.chat_id
            return msg
        return None

    @property
    def removed_message_id(self):
        return self.raw.get("removed_message_id")

    @property
    def event_data(self):
        data = self.raw.get("event_data")
        return Event(data) if isinstance(data, dict) else None

    @property
    def message(self):
        return self.new_message or self.updated_message

    def is_new_message(self):
        return self.type == self.NEW_MESSAGE

    def is_updated_message(self):
        return self.type == self.UPDATED_MESSAGE

    def is_removed_message(self):
        return self.type == self.REMOVED_MESSAGE

    def is_started_bot(self):
        return self.type == self.STARTED_BOT

    def is_stopped_bot(self):
        return self.type == self.STOPPED_BOT

    def is_event(self):
        return self.type == self.EVENT_DATA


class InlineMessage(RubikObject):
    def __init__(self, raw=None, bot=None):
        super().__init__(raw)
        self.bot = bot

    @property
    def sender_id(self):
        return self.raw.get("sender_id")

    @property
    def text(self):
        return self.raw.get("text")

    @property
    def file(self):
        return File(self.raw.get("file"))

    @property
    def location(self):
        data = self.raw.get("location")
        return Location(data) if isinstance(data, dict) else None

    @property
    def aux_data(self):
        return AuxData(self.raw.get("aux_data"))

    @property
    def message_id(self):
        return self.raw.get("message_id")

    @property
    def chat_id(self):
        return self.raw.get("chat_id")

    @property
    def button_id(self):
        return (self.raw.get("aux_data") or {}).get("button_id")

    async def reply(self, text=None, **kwargs):
        return await self.bot.send_message(self.chat_id, text, reply_to_message_id=self.message_id, **kwargs)

    async def edit_keypad(self, keypad):
        return await self.bot.edit_message_keypad(self.chat_id, self.message_id, keypad)

    async def edit_text(self, text):
        return await self.bot.edit_message_text(self.chat_id, self.message_id, text)


class BotCommand(RubikObject):
    def __init__(self, command, description):
        self.command = command
        self.description = description

    def to_dict(self):
        return {"command": self.command, "description": self.description}


__all__ = [
    "RubikObject",
    "File",
    "BotInfo",
    "Chat",
    "AuxData",
    "Location",
    "Sticker",
    "ContactMessage",
    "PollStatus",
    "Poll",
    "ForwardedFrom",
    "Message",
    "Event",
    "Update",
    "InlineMessage",
    "BotCommand",
    "StopHandler",
]
