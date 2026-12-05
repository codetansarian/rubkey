from .errors import InvalidInput


class Button:
    def __init__(self, id, text=None, type="Simple", **extra):
        self.id = str(id)
        self.text = text
        self.type = type
        self.extra = extra
        if type != "Simple" and text is None and "title" not in extra:
            raise InvalidInput(f"button {self.id} of type {type} needs text or title")

    def to_dict(self):
        data = {"id": self.id, "type": self.type, "button_text": self.text}
        data.update(self.extra)
        return data

    @staticmethod
    def selection(id, text, items=None, selection_id=None, multi_select=False, columns=1, **extra):
        return Button(
            id,
            text,
            "Selection",
            button_selection={
                "selection_id": selection_id or id,
                "search_type": "None",
                "get_type": "Local",
                "items": [
                    i if isinstance(i, dict) else {"text": i, "type": "TextOnly"}
                    for i in (items or [])
                ],
                "is_multi_selection": multi_select,
                "columns_count": str(columns),
            },
            **extra,
        )

    @staticmethod
    def calendar(id, text, calendar_type="DatePersian", min_year="1300", max_year="1500", **extra):
        return Button(
            id,
            text,
            "Calendar",
            button_calendar={
                "type": calendar_type,
                "min_year": min_year,
                "max_year": max_year,
            },
            **extra,
        )

    @staticmethod
    def number_picker(id, text, min_value=0, max_value=10, default_value=None, **extra):
        return Button(
            id,
            text,
            "NumberPicker",
            button_number_picker={
                "min_value": str(min_value),
                "max_value": str(max_value),
                "default_value": default_value,
            },
            **extra,
        )

    @staticmethod
    def string_picker(id, text, items=None, default_value=None, **extra):
        return Button(
            id,
            text,
            "StringPicker",
            button_string_picker={"items": items or [], "default_value": default_value},
            **extra,
        )

    @staticmethod
    def textbox(id, text, multi_line=False, numeric=False, placeholder=None, **extra):
        return Button(
            id,
            text,
            "Textbox",
            button_textbox={
                "type_line": "MultiLine" if multi_line else "SingleLine",
                "type_keypad": "Number" if numeric else "String",
                "place_holder": placeholder,
            },
            **extra,
        )

    @staticmethod
    def location(id, text, latitude=None, longitude=None, picker=True, **extra):
        default = {"longitude": longitude, "latitude": latitude}
        return Button(
            id,
            text,
            "Location",
            button_location={
                "default_pointer_location": default,
                "default_map_location": default,
                "type": "Picker" if picker else "View",
            },
            **extra,
        )

    @staticmethod
    def link(id, text, url, **extra):
        return Button(id, text, "Link", button_url=url, **extra)


class Row:
    def __init__(self, *buttons):
        self.buttons = list(buttons)

    def add(self, button):
        self.buttons.append(button)
        return self

    def to_dict(self):
        return {"buttons": [b.to_dict() if hasattr(b, "to_dict") else b for b in self.buttons]}


class Keypad:
    def __init__(self, *rows, resize_keyboard=True, one_time_keyboard=False):
        self.rows = []
        for r in rows:
            if isinstance(r, Row):
                self.rows.append(r)
            elif isinstance(r, (list, tuple)):
                self.rows.append(Row(*r))
            else:
                self.rows.append(Row(r))
        self.resize_keyboard = resize_keyboard
        self.one_time_keyboard = one_time_keyboard

    def row(self, *buttons):
        self.rows.append(Row(*buttons))
        return self

    def add(self, button, row=None):
        if row is None:
            self.rows.append(Row(button))
        else:
            self.rows[row].add(button)
        return self

    def to_dict(self):
        return {
            "rows": [r.to_dict() for r in self.rows],
            "resize_keyboard": self.resize_keyboard,
            "one_time_keyboard": self.one_time_keyboard,
        }
