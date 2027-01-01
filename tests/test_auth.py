"""No provider access or real credentials."""
from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock, MagicMock

from custom_components.tauron_elicznik_api.api.auth import (
    ACTION, AUTH, PORTAL, PortalSession, ServiceUnavailable,
)


def page(status=200, body="", location=None):
    ctx = MagicMock()
    response = ctx.__aenter__.return_value
    response.status = status
    response.headers = {"Location": location} if location else {}
    response.text = AsyncMock(return_value=body)
    return ctx


def form(target=AUTH + ACTION):
    return page(body=f'<form action="{target}" id="kc-form-login"></form>')


class LoginTests(IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.session = PortalSession()
        self.addAsyncCleanup(self.session.close)
        self.request = self.session._http.request = MagicMock()

    async def login(self):
        await self.session.login("test", "synthetic", lambda body: body == "account")

    async def test_redirect_drops_credentials(self):
        self.request.side_effect = [
            form(AUTH + ACTION + "?x=1&amp;y=2"),
            page(302, location=PORTAL), page(body="account"),
        ]
        await self.login()
        _, submit, final = self.request.call_args_list
        self.assertEqual(submit.args[1].query["y"], "2")
        self.assertEqual(submit.args[0], "POST")
        self.assertEqual(final.args[0], "GET")
        self.assertIsNone(final.kwargs["data"])

    async def test_reject_unsafe_actions(self):
        for target in ("http://example.org", AUTH + ".example.org" + ACTION,
                       PORTAL + ACTION, AUTH + "/other"):
            self.request.reset_mock()
            self.request.side_effect = [form(target)]
            with self.assertRaises(ServiceUnavailable):
                await self.login()
            self.request.assert_called_once()

    async def test_stop_on_redirect_or_unverified_result(self):
        for response in (page(307, location=PORTAL), page(302, location="https://example.org"),
                         page(503), form(), page(body="maintenance")):
            self.request.side_effect = [form(), response]
            with self.assertRaises(ServiceUnavailable):
                await self.login()

    async def test_isolated_cookie_jars(self):
        other = PortalSession()
        self.addAsyncCleanup(other.close)
        self.session._http.cookie_jar.update_cookies({"test": "test"})
        self.assertFalse(other._http.cookie_jar)
        await self.session.close()
        self.assertFalse(self.session._http.cookie_jar)
