"""Tests for configuration module"""

import os
import tempfile
from pathlib import Path

import pytest

from sregym_rca_agent.config import AgentConfig, LLMConfig, MCPConfig, SREGymConfig, load_config


def test_sregym_config_defaults():
    """Test SREGym config defaults"""
    config = SREGymConfig()
    assert config.api_url == "http://localhost:8000"
    assert config.agent_name == "rca-agent"
    assert config.timeout == 300


def test_llm_config_defaults():
    """Test LLM config defaults"""
    config = LLMConfig(api_key="test-key")
    assert config.api_key == "test-key"
    assert config.model == "claude-3-5-sonnet-20241022"
    assert config.temperature == 0.7


def test_mcp_config_defaults():
    """Test MCP config defaults"""
    config = MCPConfig()
    assert config.kubectl_enabled is True
    assert config.prometheus_enabled is True
    assert config.jaeger_enabled is True
    assert config.submit_enabled is True


def test_agent_config_creation():
    """Test agent config creation"""
    config = AgentConfig(
        sregym=SREGymConfig(),
        llm=LLMConfig(api_key="test-key"),
        mcp=MCPConfig(),
        debug=True,
    )
    assert config.debug is True


def test_load_config_requires_api_key(monkeypatch):
    """Test that load_config requires API key"""
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    with pytest.raises(ValueError, match="ANTHROPIC_API_KEY"):
        load_config()


def test_load_config_with_env_vars(monkeypatch):
    """Test loading config from environment variables"""
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key-123")
    monkeypatch.setenv("SREGYM_API_URL", "http://custom:8000")
    monkeypatch.setenv("LLM_MODEL", "claude-3-opus-20240229")
    monkeypatch.setenv("DEBUG", "true")

    config = load_config()
    assert config.llm.api_key == "test-key-123"
    assert config.sregym.api_url == "http://custom:8000"
    assert config.llm.model == "claude-3-opus-20240229"
    assert config.debug is True
