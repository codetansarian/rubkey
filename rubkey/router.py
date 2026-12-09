from .errors import HandlerError


class Router:
    def __init__(self, name=None):
        self.name = name
        self.message_handlers = []
        self.update_handlers = []
        self.inline_handlers = []
        self.startup_handlers = []
        self.shutdown_handlers = []
        self._children = []
        self._included = set()

    def include_router(self, router):
        if not isinstance(router, Router):
            raise HandlerError("include_router expects a Router instance")
        if router is self:
            raise HandlerError("a router cannot include itself")
        if id(router) in self._included:
            return self
        self._included.add(id(router))
        self._children.append(router)
        return self

    def _walk(self, seen=None):
        if seen is None:
            seen = set()
        if id(self) in seen:
            return
        seen.add(id(self))
        yield self
        for child in self._children:
            yield from child._walk(seen)

    def handlers_for(self, kind):
        for router in self._walk():
            yield from getattr(router, kind)

    def on_message(self, filter_func=None):
        def decorator(func):
            self.message_handlers.append((filter_func, func))
            return func

        return decorator

    def command(self, name, prefix="/"):
        from . import filters

        return self.on_message(filters.command(name, prefix))

    def on_update(self, filter_func=None):
        def decorator(func):
            self.update_handlers.append((filter_func, func))
            return func

        return decorator

    def on_inline(self, filter_func=None):
        def decorator(func):
            self.inline_handlers.append((filter_func, func))
            return func

        return decorator

    def on_button(self, button_id):
        from . import filters

        return self.on_inline(filters.button(button_id))

    def on_startup(self, func):
        self.startup_handlers.append((None, func))
        return func

    def on_shutdown(self, func):
        self.shutdown_handlers.append((None, func))
        return func
