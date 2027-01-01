"""Private, in-memory eLicznik session. Construct one per config entry."""
import asyncio
from html.parser import HTMLParser
from typing import Callable
from urllib.parse import urljoin

import aiohttp
from yarl import URL

from .response import ServiceUnavailable

AUTH = "https://logowanie.tauron-dystrybucja.pl"
PORTAL = "https://elicznik.tauron-dystrybucja.pl"
START = AUTH + "/login?service=" + PORTAL
ACTION = "/realms/ext/login-actions/authenticate"


class LoginForm(HTMLParser):
    def __init__(self):
        super().__init__()
        self.actions = []

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        if tag == "form" and fields.get("id") == "kc-form-login":
            self.actions.append(fields.get("action"))

    def target(self):
        if len(self.actions) != 1 or not self.actions[0]:
            raise ServiceUnavailable()
        url = checked(self.actions[0])
        if str(url.origin()) != AUTH or url.raw_path != ACTION:
            raise ServiceUnavailable()
        return url


def checked(address):
    try:
        url = URL(address)
        if url.user is None and str(url.origin()) in (AUTH, PORTAL):
            return url
    except ValueError:
        pass
    raise ServiceUnavailable()


class PortalSession:
    def __init__(self):
        self._http = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=15))

    async def close(self):
        self._http.cookie_jar.clear()
        await self._http.close()

    async def _page(self, url, data=None):
        for _ in range(8):
            method = "POST" if data is not None else "GET"
            async with self._http.request(
                method, url, data=data, allow_redirects=False
            ) as response:
                if response.status in (301, 302, 303, 307, 308):
                    location = response.headers.get("Location")
                    if not location or (data is not None and response.status in (307, 308)):
                        raise ServiceUnavailable()
                    url = checked(urljoin(str(url), location))
                    data = None
                    continue
                if response.status != 200:
                    raise ServiceUnavailable()
                body = await response.text()
                form = LoginForm()
                form.feed(body)
                form.close()
                return url, form, body
        raise ServiceUnavailable()

    async def login(self, username: str, password: str, verified: Callable[[str], bool]):
        """Require a caller-supplied account check on the final portal page."""
        try:
            url, form, _ = await self._page(checked(START))
            if str(url.origin()) != AUTH:
                raise ServiceUnavailable()
            url, result, body = await self._page(
                form.target(),
                {"username": username, "password": password, "credentialId": ""},
            )
            if str(url.origin()) != PORTAL or result.actions or not verified(body):
                raise ServiceUnavailable()
        except (aiohttp.ClientError, asyncio.TimeoutError, ValueError):
            raise ServiceUnavailable() from None
