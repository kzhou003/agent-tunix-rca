"""Async client for interacting with SREGym platform"""

import asyncio
from typing import Any, Optional

import aiohttp

from .config import SREGymConfig


class AsyncSREGymClient:
    """Async HTTP client for SREGym API"""

    def __init__(self, config: SREGymConfig):
        self.config = config
        self.base_url = config.api_url
        self.session: Optional[aiohttp.ClientSession] = None

    async def _ensure_session(self) -> aiohttp.ClientSession:
        """Ensure session is initialized"""
        if self.session is None:
            self.session = aiohttp.ClientSession()
        return self.session

    async def get_status(self) -> dict[str, Any]:
        """Get current evaluation stage"""
        session = await self._ensure_session()
        async with session.get(
            f"{self.base_url}/status",
            timeout=aiohttp.ClientTimeout(total=self.config.timeout),
        ) as response:
            response.raise_for_status()
            return await response.json()

    async def get_problem(self) -> dict[str, Any]:
        """Get problem ID and metadata"""
        session = await self._ensure_session()
        async with session.get(
            f"{self.base_url}/get_problem",
            timeout=aiohttp.ClientTimeout(total=self.config.timeout),
        ) as response:
            response.raise_for_status()
            return await response.json()

    async def get_app(self) -> dict[str, Any]:
        """Get deployed application information"""
        session = await self._ensure_session()
        async with session.get(
            f"{self.base_url}/get_app",
            timeout=aiohttp.ClientTimeout(total=self.config.timeout),
        ) as response:
            response.raise_for_status()
            return await response.json()

    async def submit_diagnosis(self, diagnosis: str) -> dict[str, Any]:
        """Submit diagnosis to the conductor"""
        return await self.submit(
            solution_type="diagnosis",
            solution=diagnosis,
        )

    async def submit_mitigation(self, mitigation: str) -> dict[str, Any]:
        """Submit mitigation solution to the conductor"""
        return await self.submit(
            solution_type="mitigation",
            solution=mitigation,
        )

    async def submit(
        self,
        solution_type: str,
        solution: str,
    ) -> dict[str, Any]:
        """Submit a solution to the conductor"""
        session = await self._ensure_session()
        payload = {
            "solution_type": solution_type,
            "solution": solution,
        }
        async with session.post(
            f"{self.base_url}/submit",
            json=payload,
            timeout=aiohttp.ClientTimeout(total=self.config.timeout),
        ) as response:
            response.raise_for_status()
            return await response.json()

    async def close(self) -> None:
        """Close the session"""
        if self.session:
            await self.session.close()

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()
