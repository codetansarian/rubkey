import asyncio
import mimetypes

import aiohttp

from .errors import NetworkError


class AsyncHTTP:
    def __init__(self, timeout=20, retries=3, backoff=0.5):
        self.timeout = timeout
        self.retries = retries
        self.backoff = backoff
        self._session = None
        self._owner = True

    async def session(self):
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=self.timeout),
                connector=aiohttp.TCPConnector(limit=100, ttl_dns_cache=300),
            )
        return self._session

    async def post_json(self, url, payload=None):
        last = None
        for attempt in range(self.retries + 1):
            session = await self.session()
            try:
                async with session.post(url, json=payload) as resp:
                    if resp.status == 200:
                        return await resp.json(content_type=None)
                    body = await resp.text()
                    last = NetworkError(f"http {resp.status} from {url}: {body[:120]}")
            except (aiohttp.ClientError, asyncio.TimeoutError) as e:
                last = e
            if attempt < self.retries:
                await asyncio.sleep(self.backoff * (2 ** attempt))
        raise NetworkError(f"request failed: {last}")

    async def upload(self, url, data, filename, mime):
        last = None
        for attempt in range(self.retries + 1):
            session = await self.session()
            try:
                form = aiohttp.FormData()
                form.add_field("file", data, filename=filename, content_type=mime)
                async with session.post(url, data=form, timeout=aiohttp.ClientTimeout(total=600)) as resp:
                    if resp.status == 200:
                        return await resp.json(content_type=None)
                    body = await resp.text()
                    last = NetworkError(f"upload http {resp.status} from {url}: {body[:120]}")
            except (aiohttp.ClientError, asyncio.TimeoutError) as e:
                last = e
            if attempt < self.retries:
                await asyncio.sleep(self.backoff * (2 ** attempt))
        raise NetworkError(f"upload failed: {last}")

    async def download(self, url):
        session = await self.session()
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=600)) as resp:
            if resp.status != 200:
                raise NetworkError(f"download http {resp.status} from {url}")
            return await resp.read()

    async def close(self):
        if self._session and not self._session.closed and self._owner:
            await self._session.close()


def guess_mime(name):
    return mimetypes.guess_type(name)[0] or "application/octet-stream"
