from .errors import InvalidInput

META_TYPES = ("Bold", "Italic", "Mono", "Underline", "Strike", "Spoiler", "Quote", "Pre")


class Metadata:
    def __init__(self, text=""):
        self.text = str(text)
        self.parts = []

    def find(self, needle, start=0):
        index = self.text.find(needle, start)
        if index < 0:
            raise InvalidInput(f"'{needle}' not found in text")
        length = len(self.text[index : index + len(needle)].encode("utf-16-le")) // 2
        offset = len(self.text[:index].encode("utf-16-le")) // 2
        return offset, length

    def add(self, meta_type, start, length, **extra):
        part = {"type": meta_type, "from_index": start, "length": length}
        part.update(extra)
        self.parts.append(part)
        return self

    def bold(self, start_or_needle, length=None):
        if length is None:
            start, length = self.find(start_or_needle)
        else:
            start = start_or_needle
        return self.add("Bold", start, length)

    def italic(self, start_or_needle, length=None):
        if length is None:
            start, length = self.find(start_or_needle)
        else:
            start = start_or_needle
        return self.add("Italic", start, length)

    def underline(self, start_or_needle, length=None):
        if length is None:
            start, length = self.find(start_or_needle)
        else:
            start = start_or_needle
        return self.add("Underline", start, length)

    def strike(self, start_or_needle, length=None):
        if length is None:
            start, length = self.find(start_or_needle)
        else:
            start = start_or_needle
        return self.add("Strike", start, length)

    def mono(self, start_or_needle, length=None):
        if length is None:
            start, length = self.find(start_or_needle)
        else:
            start = start_or_needle
        return self.add("Mono", start, length)

    def spoiler(self, start_or_needle, length=None):
        if length is None:
            start, length = self.find(start_or_needle)
        else:
            start = start_or_needle
        return self.add("Spoiler", start, length)

    def quote(self, start_or_needle, length=None):
        if length is None:
            start, length = self.find(start_or_needle)
        else:
            start = start_or_needle
        return self.add("Quote", start, length)

    def pre(self, start_or_needle, length=None, language=None):
        if length is None:
            start, length = self.find(start_or_needle)
        else:
            start = start_or_needle
        extra = {"code_language": language} if language else {}
        return self.add("Pre", start, length, **extra)

    def link(self, start_or_needle, url, length=None):
        if length is None:
            start, length = self.find(start_or_needle)
        else:
            start = start_or_needle
        return self.add("Link", start, length, link_url=url)

    def mention(self, start_or_needle, user_id, length=None):
        if length is None:
            start, length = self.find(start_or_needle)
        else:
            start = start_or_needle
        return self.add("MentionText", start, length, mention_text_user_id=user_id)

    def to_dict(self):
        return {"meta_data_parts": self.parts}
