"""Configuration management for the RCA agent"""

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv


@dataclass
class SREGymConfig:
    """Configuration for SREGym interaction"""

    api_url: str = "http://localhost:8000"
    agent_name: str = "rca-agent"
    timeout: int = 300


@dataclass
class LLMConfig:
    """Configuration for LLM model"""

    api_key: str
    model: str = "claude-3-5-sonnet-20241022"
    temperature: float = 0.7
    max_tokens: int = 4096


@dataclass
class MCPConfig:
    """Configuration for MCP servers"""

    kubectl_enabled: bool = True
    prometheus_enabled: bool = True
    jaeger_enabled: bool = True
    submit_enabled: bool = True


@dataclass
class AgentConfig:
    """Complete agent configuration"""

    sregym: SREGymConfig
    llm: LLMConfig
    mcp: MCPConfig
    debug: bool = False


def load_config() -> AgentConfig:
    """Load configuration from environment variables"""
    env_file = Path(__file__).parent.parent / ".env"
    if env_file.exists():
        load_dotenv(env_file)

    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise ValueError("ANTHROPIC_API_KEY environment variable is required")

    return AgentConfig(
        sregym=SREGymConfig(
            api_url=os.getenv("SREGYM_API_URL", "http://localhost:8000"),
            agent_name=os.getenv("SREGYM_AGENT_NAME", "rca-agent"),
            timeout=int(os.getenv("SREGYM_TIMEOUT", "300")),
        ),
        llm=LLMConfig(
            api_key=api_key,
            model=os.getenv("LLM_MODEL", "claude-3-5-sonnet-20241022"),
            temperature=float(os.getenv("LLM_TEMPERATURE", "0.7")),
            max_tokens=int(os.getenv("LLM_MAX_TOKENS", "4096")),
        ),
        mcp=MCPConfig(
            kubectl_enabled=os.getenv("MCP_KUBECTL_ENABLED", "true").lower() == "true",
            prometheus_enabled=os.getenv("MCP_PROMETHEUS_ENABLED", "true").lower() == "true",
            jaeger_enabled=os.getenv("MCP_JAEGER_ENABLED", "true").lower() == "true",
            submit_enabled=os.getenv("MCP_SUBMIT_ENABLED", "true").lower() == "true",
        ),
        debug=os.getenv("DEBUG", "false").lower() == "true",
    )
