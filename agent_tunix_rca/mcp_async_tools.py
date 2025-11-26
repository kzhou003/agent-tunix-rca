"""Async MCP-based tools for RCA agent"""

from typing import Any, Optional

import aiohttp


class AsyncMCPToolClient:
    """Async client for accessing MCP tools"""

    def __init__(self, base_url: str = "http://localhost:5000"):
        self.base_url = base_url
        self.session: Optional[aiohttp.ClientSession] = None

    async def _ensure_session(self) -> aiohttp.ClientSession:
        """Ensure session is initialized"""
        if self.session is None:
            self.session = aiohttp.ClientSession()
        return self.session

    async def call_tool(
        self,
        tool_type: str,
        operation: str,
        **kwargs,
    ) -> dict[str, Any]:
        """Call a tool via MCP protocol"""
        session = await self._ensure_session()
        payload = {
            "operation": operation,
            **kwargs,
        }
        async with session.post(
            f"{self.base_url}/{tool_type}_mcp_tools",
            json=payload,
            timeout=aiohttp.ClientTimeout(total=30),
        ) as response:
            response.raise_for_status()
            return await response.json()

    async def run_kubectl(self, command: str) -> str:
        """Execute kubectl command"""
        result = await self.call_tool("kubectl", "run", command=command)
        return result.get("output", "")

    async def query_prometheus(self, query: str, step: str = "15s") -> dict[str, Any]:
        """Query Prometheus metrics"""
        result = await self.call_tool("prometheus", "query", query=query, step=step)
        return result.get("data", {})

    async def get_traces(
        self,
        service: str,
        limit: int = 10,
    ) -> list[dict[str, Any]]:
        """Get traces from Jaeger"""
        result = await self.call_tool("jaeger", "search", service=service, limit=limit)
        return result.get("traces", [])

    async def submit_solution(
        self,
        solution_type: str,
        solution: str,
    ) -> dict[str, Any]:
        """Submit solution via MCP"""
        result = await self.call_tool(
            "submit",
            "submit_solution",
            solution_type=solution_type,
            solution=solution,
        )
        return result

    async def close(self) -> None:
        """Close the session"""
        if self.session:
            await self.session.close()

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()
