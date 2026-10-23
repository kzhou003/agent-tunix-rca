"""Client for interacting with SREGym platform"""

import json
from typing import Any, Optional

import requests

from .config import SREGymConfig


class SREGymClient:
    """HTTP client for SREGym API"""

    def __init__(self, config: SREGymConfig):
        self.config = config
        self.base_url = config.api_url
        self.session = requests.Session()

    def get_status(self) -> dict[str, Any]:
        """Get current evaluation stage"""
        response = self.session.get(
            f"{self.base_url}/status",
            timeout=self.config.timeout,
        )
        response.raise_for_status()
        return response.json()

    def get_problem(self) -> dict[str, Any]:
        """Get problem ID and metadata"""
        response = self.session.get(
            f"{self.base_url}/get_problem",
            timeout=self.config.timeout,
        )
        response.raise_for_status()
        return response.json()

    def get_app(self) -> dict[str, Any]:
        """Get deployed application information"""
        response = self.session.get(
            f"{self.base_url}/get_app",
            timeout=self.config.timeout,
        )
        response.raise_for_status()
        return response.json()

    def submit_diagnosis(self, diagnosis: str) -> dict[str, Any]:
        """Submit diagnosis to the conductor"""
        return self.submit(
            solution_type="diagnosis",
            solution=diagnosis,
        )

    def submit_mitigation(self, mitigation: str) -> dict[str, Any]:
        """Submit mitigation solution to the conductor"""
        return self.submit(
            solution_type="mitigation",
            solution=mitigation,
        )

    def submit(
        self,
        solution_type: str,
        solution: str,
    ) -> dict[str, Any]:
        """Submit a solution to the conductor"""
        payload = {
            "solution_type": solution_type,
            "solution": solution,
        }
        response = self.session.post(
            f"{self.base_url}/submit",
            json=payload,
            timeout=self.config.timeout,
        )
        response.raise_for_status()
        return response.json()

    def close(self) -> None:
        """Close the session"""
        self.session.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
