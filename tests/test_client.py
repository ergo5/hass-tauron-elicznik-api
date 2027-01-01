"""Synthetic session lifecycle tests."""
import asyncio
from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock

from custom_components.tauron_elicznik_api.api.client import EnergyClient
from custom_components.tauron_elicznik_api.api.response import (
    AuthenticationRequired,
    ServiceUnavailable,
)

OK = (200, '{"success":true,"data":{"value":0}}')
EXPIRED = (401, "")


class SessionTests(IsolatedAsyncioTestCase):
    async def test_parallel_reads_share_refresh(self):
        login = AsyncMock(side_effect=self.pause)
        client = EnergyClient(login)
        fetch = AsyncMock(side_effect=[EXPIRED, OK, OK])
        results = await asyncio.gather(client.read(fetch), client.read(fetch))
        self.assertEqual(results, [{"value": 0}] * 2)
        login.assert_awaited_once()
        self.assertEqual(fetch.await_count, 3)

    async def pause(self):
        await asyncio.sleep(0)

    async def test_rejection_blocks_future_reads(self):
        for error, attempts in [(AuthenticationRequired(), 1), (None, 2)]:
            login = AsyncMock(side_effect=error)
            client = EnergyClient(login)
            fetch = AsyncMock(return_value=EXPIRED)
            for _ in range(2):
                with self.assertRaises(AuthenticationRequired):
                    await client.read(fetch)
            login.assert_awaited_once()
            self.assertEqual(fetch.await_count, attempts)

    async def test_outage_and_recovery(self):
        for failure in [(429, ""), (503, ""), asyncio.TimeoutError(), ConnectionError()]:
            now = 0
            login = AsyncMock()
            client = EnergyClient(login, clock=lambda: now)
            fetch = AsyncMock(side_effect=[failure, OK])
            for now in (0, 59):
                with self.assertRaises(ServiceUnavailable):
                    await client.read(fetch)
            fetch.assert_awaited_once()
            now = 60
            self.assertEqual(await client.read(fetch), {"value": 0})
            login.assert_not_awaited()
