import asyncio
from collections import deque

from . import console
from .errors import APIError, AuthError, InvalidInput, InvalidToken, NetworkError, StopHandler
from .filters import Filter
from .router import Router
from .types import InlineMessage, Update

__author__ = "Codetansarian"
__docs__ = "https://github.com/codetansarian/rubkey"

SEEN_LIMIT = 5000


class Dispatcher:
    def __init__(self, bot, poll_interval=0.4, drain_on_start=True, max_backoff=8.0):
        self.bot = bot
        self.router = Router("root")
        self.poll_interval = poll_interval
        self.drain_on_start = drain_on_start
        self.max_backoff = max_backoff
        self.running = False
        self._chat_locks = {}
        self._tasks = set()
        self._seen = set()
        self._seen_order = deque()

    def _remember(self, key):
        if key in self._seen:
            return False
        self._seen.add(key)
        self._seen_order.append(key)
        while len(self._seen_order) > SEEN_LIMIT:
            self._seen.discard(self._seen_order.popleft())
        return True

    def include_router(self, router):
        self.router.include_router(router)
        return self

    def on_message(self, filter_func=None):
        return self.router.on_message(filter_func)

    def command(self, name, prefix="/"):
        return self.router.command(name, prefix)

    def on_update(self, filter_func=None):
        return self.router.on_update(filter_func)

    def on_inline(self, filter_func=None):
        return self.router.on_inline(filter_func)

    def on_button(self, button_id):
        return self.router.on_button(button_id)

    def on_startup(self, func):
        return self.router.on_startup(func)

    def on_shutdown(self, func):
        return self.router.on_shutdown(func)

    def stop(self):
        self.running = False

    async def start(self):
        console.docs_line(__docs__)
        console.please_wait()
        started = False
        try:
            try:
                await self.bot.get_me()
            except APIError as e:
                console.invalid_token()
                raise InvalidToken(f"token rejected by botapi [{e.status or e.detail}]") from None
            except NetworkError as e:
                console.error(f"Network error while checking token: {e}")
                raise
            offset_id, drained = self.bot.offset.load()
            if self.drain_on_start and not drained:
                await self._drain_backlog()
            await self._run_startup()
            self.running = True
            started = True
            console.bot_running()
            await self._loop()
        finally:
            self.running = False
            try:
                if started:
                    await self._run_shutdown()
            finally:
                await self.bot.close()

    async def _drain_backlog(self):
        total = 0
        next_offset = None
        while True:
            updates, new_offset = await self.bot.get_updates(offset_id=next_offset, limit=100)
            if not updates or not new_offset:
                break
            if new_offset == next_offset:
                break
            total += len(updates)
            next_offset = new_offset
            self.bot.offset.save(next_offset, drained=True)
            previous_offset = next_offset
        self.bot.offset.mark_drained()
        if total:
            console.info(f"drained {total} update(s) from backlog")

    async def _run_startup(self):
        for _, func in self.router.handlers_for("startup_handlers"):
            try:
                await self._maybe_await(func(self.bot))
            except Exception as e:
                console.handler_error("startup", e)

    async def _run_shutdown(self):
        for _, func in self.router.handlers_for("shutdown_handlers"):
            try:
                await self._maybe_await(func(self.bot))
            except Exception as e:
                console.handler_error("shutdown", e)

    async def _loop(self):
        offset_id, _ = self.bot.offset.load()
        backoff = self.poll_interval
        api_failures = 0
        while self.running:
            try:
                updates, next_offset = await self.bot.get_updates(offset_id=offset_id, limit=100)
                api_failures = 0
                if next_offset:
                    offset_id = next_offset
                    self.bot.offset.save(offset_id)
                backoff = self.poll_interval
                for raw in updates:
                    await self._dispatch_raw(raw)
            except AuthError:
                console.error("Invalid token, stopping the bot")
                self.running = False
            except (NetworkError, asyncio.TimeoutError) as e:
                console.warn(f"poll retry: {e}")
                await asyncio.sleep(backoff)
                backoff = min(backoff * 2, self.max_backoff)
            except APIError as e:
                api_failures += 1
                if offset_id:
                    console.warn(f"poll retry without offset after {type(e).__name__}: {e}")
                    offset_id = None
                elif api_failures >= 3:
                    console.error(f"botapi keeps rejecting getUpdates, stopping the bot: {e}")
                    self.running = False
                    break
                else:
                    console.warn(f"poll retry: {e}")
                    await asyncio.sleep(backoff)
                    backoff = min(backoff * 2, self.max_backoff)
            except Exception as e:
                console.error(f"  unexpected poll error: {type(e).__name__}: {e}")
                await asyncio.sleep(backoff)
                backoff = min(backoff * 2, self.max_backoff)
            if self.running:
                await asyncio.sleep(self.poll_interval)

    async def _dispatch_raw(self, raw):
        if not isinstance(raw, dict):
            return
        if "inline_message" in raw:
            inline = InlineMessage(raw["inline_message"], bot=self.bot)
            key = ("inline", inline.chat_id, inline.message_id, inline.aux_data.button_id)
            if not self._remember(key):
                return
            await self._dispatch_inline(inline)
            return
        update = Update(raw, bot=self.bot)
        key = (update.type, update.chat_id, self._update_marker(update))
        if not self._remember(key):
            return
        await self._dispatch_update(update)

    def _update_marker(self, update):
        msg = update.message
        if msg is not None:
            return f"msg:{msg.message_id}"
        if update.removed_message_id:
            return f"del:{update.removed_message_id}"
        event = update.event_data
        if event is not None:
            return f"evt:{event.type}:{update.raw.get('chat_id')}"
        return repr(update.raw)[:80]

    async def _dispatch_update(self, update):
        for filter_func, func in self.router.handlers_for("update_handlers"):
            if await self._filter_ok(filter_func, update):
                try:
                    await self._maybe_await(func(update))
                except StopHandler:
                    return
                except Exception as e:
                    console.handler_error(update.raw, e)
        msg = update.message
        if msg is None:
            return
        for filter_func, func in self.router.handlers_for("message_handlers"):
            if await self._filter_ok(filter_func, update):
                stop = await self._run_chat_ordered(update.chat_id, func, msg)
                if stop:
                    return

    async def _run_chat_ordered(self, chat_id, func, msg):
        lock = self._chat_locks.setdefault(chat_id, asyncio.Lock())
        async with lock:
            try:
                await self._maybe_await(func(msg))
            except StopHandler:
                return True
            except Exception as e:
                console.handler_error(msg.raw, e)
        return False

    async def _dispatch_inline(self, inline):
        for filter_func, func in self.router.handlers_for("inline_handlers"):
            if await self._filter_ok(filter_func, inline):
                try:
                    await self._maybe_await(func(inline))
                except StopHandler:
                    return
                except Exception as e:
                    console.handler_error(inline.raw, e)

    async def _filter_ok(self, filter_func, obj):
        if filter_func is None:
            return True
        try:
            if isinstance(filter_func, Filter):
                return bool(await filter_func.check(self.bot, obj))
            return bool(await self._maybe_await(filter_func(self.bot, obj)))
        except Exception as e:
            console.warn(f"  filter crashed, skipping handler: {type(e).__name__}: {e}")
            return False

    async def _maybe_await(self, value):
        if hasattr(value, "__await__"):
            return await value
        return value

    async def handle_webhook(self, body):
        if not isinstance(body, dict):
            raise InvalidInput("webhook body must be a json dict")
        if "inline_message" in body:
            inline = InlineMessage(body["inline_message"], bot=self.bot)
            await self._dispatch_inline(inline)
            return
        update = Update(body.get("update") or body, bot=self.bot)
        await self._dispatch_update(update)

    def run(self):
        try:
            asyncio.run(self.start())
        except KeyboardInterrupt:
            self.running = False
        except (AuthError, InvalidToken):
            self.running = False
        except NetworkError as e:
            console.error(f"network error, bot stopped: {e}")
        except InvalidInput as e:
            console.error(f"bad input, bot stopped: {e}")


__all__ = ["Dispatcher"]
