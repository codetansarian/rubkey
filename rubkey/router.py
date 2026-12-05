from .errors import HandlerError, StopHandler


class Router:
    def __init__(self, name=None):
        self.name = name
        self.message_handlers = []
        self.update_handlers = []
        self.inline_handlers = []
        self.startup_handlers = []
        self.shutdown_handlers = []

    def include_router(self, router):
        if not isinstance(router, Router):
            raise HandlerError("include_router expects a Router instance")
        self.message_handlers.extend(router.message_handlers)
        self.update_handlers.extend(router.update_handlers)
        self.inline_handlers.extend(router.inline_handlers)
        self.startup_handlers.extend(router.startup_handlers)
        self.shutdown_handlers.extend(router.shutdown_handlers)
        return self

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
