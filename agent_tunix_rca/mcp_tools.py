"""MCP-based tools for RCA agent"""

from typing import Any, Optional

import requests


class MCPToolClient:
    """Client for accessing MCP tools"""

    def __init__(self, base_url: str = "http://localhost:5000"):
        self.base_url = base_url

    def call_tool(
        self,
        tool_type: str,
        operation: str,
        **kwargs,
    ) -> dict[str, Any]:
        """Call a tool via MCP protocol"""
        payload = {
            "operation": operation,
            **kwargs,
        }
        response = requests.post(
            f"{self.base_url}/{tool_type}_mcp_tools",
            json=payload,
            timeout=30,
        )
        response.raise_for_status()
        return response.json()

    def run_kubectl(self, command: str) -> str:
        """Execute kubectl command"""
        result = self.call_tool("kubectl", "run", command=command)
        return result.get("output", "")

    def query_prometheus(self, query: str, step: str = "15s") -> dict[str, Any]:
        """Query Prometheus metrics"""
        result = self.call_tool("prometheus", "query", query=query, step=step)
        return result.get("data", {})

    def get_traces(
        self,
        service: str,
        limit: int = 10,
    ) -> list[dict[str, Any]]:
        """Get traces from Jaeger"""
        result = self.call_tool("jaeger", "search", service=service, limit=limit)
        return result.get("traces", [])

    def submit_solution(
        self,
        solution_type: str,
        solution: str,
    ) -> dict[str, Any]:
        """Submit solution via MCP"""
        result = self.call_tool(
            "submit",
            "submit_solution",
            solution_type=solution_type,
            solution=solution,
        )
        return result
