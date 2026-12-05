import re


class Filter:
    def __init__(self, predicate):
        self._predicate = predicate

    async def check(self, bot, update):
        result = self._predicate(bot, update)
        if hasattr(result, "__await__"):
            result = await result
        return bool(result)

    def __and__(self, other):
        async def both(bot, update):
            return await self.check(bot, update) and await other.check(bot, update)

        return Filter(both)

    def __or__(self, other):
        async def either(bot, update):
            return await self.check(bot, update) or await other.check(bot, update)

        return Filter(either)

    def __invert__(self):
        async def negate(bot, update):
            return not await self.check(bot, update)

        return Filter(negate)


def text(value, exact=True):
    def check(bot, update):
        msg = update.message
        if msg is None or msg.text is None:
            return False
        return msg.text.strip() == value if exact else value in msg.text

    return Filter(check)


def command(name, prefix="/"):
    name = name.lstrip(prefix)

    def check(bot, update):
        msg = update.new_message
        if msg is None or msg.text is None:
            return False
        body = msg.text.strip()
        if not body.startswith(prefix):
            return False
        parts = body[len(prefix):].split()
        return bool(parts) and parts[0].split("@")[0] == name

    return Filter(check)


def regex(pattern, flags=0):
    compiled = re.compile(pattern, flags)

    def check(bot, update):
        msg = update.message
        return msg is not None and msg.text is not None and compiled.search(msg.text) is not None

    return Filter(check)


def starts_with(prefix):
    def check(bot, update):
        msg = update.message
        return msg is not None and msg.text is not None and msg.text.startswith(prefix)

    return Filter(check)


def contains(needle):
    return text(needle, exact=False)


def chat_type(value):
    prefixes = {"User": "b0", "Group": "g0", "Channel": "c0"}
    prefix = prefixes.get(value)

    def check(bot, update):
        if prefix is None or update.chat_id is None:
            return False
        return str(update.chat_id).startswith(prefix)

    return Filter(check)


private = chat_type("User")
group = chat_type("Group")
channel = chat_type("Channel")


def sender(user_id):
    def check(bot, update):
        msg = update.message
        return msg is not None and str(msg.sender_id) == str(user_id)

    return Filter(check)


def chat_id(value):
    def check(bot, update):
        return str(update.chat_id) == str(value)

    return Filter(check)


def message_type(check_type):
    def check(bot, update):
        return update.type == check_type

    return Filter(check)


new_message = message_type("NewMessage")
updated_message = message_type("UpdatedMessage")
removed_message = message_type("RemovedMessage")
started_bot = message_type("StartedBot")
stopped_bot = message_type("StoppedBot")
event_data = message_type("EventData")


def _has_file(bot, update):
    msg = update.message
    return msg is not None and msg.raw.get("file") is not None


has_file = Filter(_has_file)


def file_kind(kind):
    def check(bot, update):
        msg = update.message
        if msg is None:
            return False
        data = msg.raw.get("file")
        return isinstance(data, dict) and data.get("file_name", "").endswith(kind)

    return Filter(check)


def has_sticker(bot, update):
    msg = update.message
    return msg is not None and msg.raw.get("sticker") is not None


def has_poll(bot, update):
    msg = update.message
    return msg is not None and msg.raw.get("poll") is not None


def has_location(bot, update):
    msg = update.message
    return msg is not None and msg.raw.get("location") is not None


def has_contact(bot, update):
    msg = update.message
    return msg is not None and msg.raw.get("contact_message") is not None


sticker = Filter(has_sticker)
poll = Filter(has_poll)
location = Filter(has_location)
contact = Filter(has_contact)


def _aux_of(obj):
    aux = getattr(obj, "aux_data", None)
    if aux is not None:
        return aux
    msg = getattr(obj, "message", None)
    if msg is not None:
        return getattr(msg, "aux_data", None)
    return None


def button(button_id):
    def check(bot, update):
        aux = _aux_of(update)
        return aux is not None and aux.button_id == str(button_id)

    return Filter(check)


def start_id(value):
    def check(bot, update):
        aux = _aux_of(update)
        return aux is not None and aux.start_id == str(value)

    return Filter(check)


def custom(func):
    return Filter(func)
