"""Read-only client for the MustardOS web dashboard."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from typing import Any

import aiohttp

from .const import REQUEST_TIMEOUT


class MustardOSError(Exception):
    """The console could not be reached or gave an unusable answer."""


@dataclass(frozen=True, slots=True)
class MustardOSData:
    """One reading of the console."""

    status: dict[str, Any]
    detail: dict[str, Any]


class MustardOSClient:
    """Read the state files served by the MustardOS web dashboard."""

    def __init__(self, session: aiohttp.ClientSession, host: str) -> None:
        """Initialise the client."""
        self._session = session
        self._base = f"http://{host}"

    async def _get(self, name: str) -> dict[str, Any]:
        try:
            async with self._session.get(
                f"{self._base}/state/{name}.json",
                timeout=aiohttp.ClientTimeout(total=REQUEST_TIMEOUT),
            ) as response:
                response.raise_for_status()
                data = await response.json(content_type=None)
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            raise MustardOSError(f"Cannot read {name}: {err!r}") from err
        if not isinstance(data, dict):
            raise MustardOSError(f"Unexpected content in {name}")
        return data

    async def async_get_data(self) -> MustardOSData:
        """Read the status and detail files."""
        status, detail = await asyncio.gather(self._get("status"), self._get("detail"))
        if "device" not in status or "system" not in detail:
            raise MustardOSError("The answer does not come from MustardOS")
        return MustardOSData(status, detail)
