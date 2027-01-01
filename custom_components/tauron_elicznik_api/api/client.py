"""Serialize energy reads for one config entry and its private transport."""
import asyncio
from time import monotonic
from typing import Awaitable, Callable

from .response import AuthenticationRequired, ServiceUnavailable, decode_energy


class EnergyClient:
    """Start with an existing session. Replace this client after reauth.

    The transport must bound request duration and normalize provider errors.
    Login raises AuthenticationRequired only for confirmed rejection.
    """

    def __init__(
        self,
        login: Callable[[], Awaitable[None]],
        *,
        clock: Callable[[], float] = monotonic,
    ) -> None:
        self._login = login
        self._clock = clock
        self._lock = asyncio.Lock()
        self._resume = float("-inf")
        self._blocked = False

    async def read(self, fetch: Callable[[], Awaitable[tuple[int, str]]]) -> dict:
        """Replay an idempotent read once after refreshing an expired session."""
        async with self._lock:
            if self._blocked:
                raise AuthenticationRequired()
            if self._clock() < self._resume:
                raise ServiceUnavailable()
            try:
                try:
                    return decode_energy(*await fetch())
                except AuthenticationRequired:
                    await self._login()
                    return decode_energy(*await fetch())
            except AuthenticationRequired:
                self._blocked = True
                raise
            except (ServiceUnavailable, asyncio.TimeoutError, ConnectionError):
                self._resume = self._clock() + 60
                raise ServiceUnavailable() from None
