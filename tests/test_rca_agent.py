"""Tests for RCA agent"""

import json

import pytest

from sregym_rca_agent.config import AgentConfig, LLMConfig, MCPConfig, SREGymConfig
from sregym_rca_agent.rca_agent import RCAAgent, RCAState


@pytest.fixture
def test_config():
    """Fixture providing test configuration"""
    return AgentConfig(
        sregym=SREGymConfig(api_url="http://localhost:8000"),
        llm=LLMConfig(api_key="test-key"),
        mcp=MCPConfig(),
    )


def test_rca_state_creation():
    """Test RCA state creation"""
    state = RCAState(problem_id="test_problem")
    assert state.problem_id == "test_problem"
    assert state.current_stage == "initialization"
    assert state.observations == []


def test_rca_state_with_observations():
    """Test RCA state with observations"""
    observations = ["obs1", "obs2"]
    state = RCAState(problem_id="test", observations=observations)
    assert state.observations == observations


def test_diagnosis_prompt_formatting():
    """Test diagnosis prompt formatting"""
    agent = RCAAgent(
        AgentConfig(
            sregym=SREGymConfig(),
            llm=LLMConfig(api_key="test"),
            mcp=MCPConfig(),
        )
    )

    prompt = agent.DIAGNOSIS_PROMPT.format(
        problem_id="test_id",
        problem_description="Test problem",
        observations="Test observation",
    )

    assert "test_id" in prompt
    assert "Test problem" in prompt
    assert "Test observation" in prompt


def test_mitigation_prompt_formatting():
    """Test mitigation prompt formatting"""
    agent = RCAAgent(
        AgentConfig(
            sregym=SREGymConfig(),
            llm=LLMConfig(api_key="test"),
            mcp=MCPConfig(),
        )
    )

    prompt = agent.MITIGATION_PROMPT.format(
        root_cause="Test cause",
        problem_description="Test problem",
        app_info="{}",
    )

    assert "Test cause" in prompt
    assert "Test problem" in prompt
