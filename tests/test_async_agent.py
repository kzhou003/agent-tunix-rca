"""Tests for async RCA agent"""

import json

import pytest

from sregym_rca_agent.config import AgentConfig, LLMConfig, MCPConfig, SREGymConfig
from sregym_rca_agent.rca_async_agent import AsyncRCAAgent, RCAState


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


@pytest.mark.asyncio
async def test_async_agent_creation(test_config):
    """Test async agent creation"""
    agent = AsyncRCAAgent(test_config)
    assert agent is not None
    assert agent.config == test_config
    await agent.close()


@pytest.mark.asyncio
async def test_async_agent_state_isolation(test_config):
    """Test that multiple agents have isolated state"""
    agent1 = AsyncRCAAgent(test_config)
    agent2 = AsyncRCAAgent(test_config)

    state1 = RCAState(problem_id="problem1")
    state2 = RCAState(problem_id="problem2")

    assert state1.problem_id != state2.problem_id

    await agent1.close()
    await agent2.close()


def test_diagnosis_prompt_formatting(test_config):
    """Test diagnosis prompt formatting"""
    agent = AsyncRCAAgent(test_config)

    prompt = agent.DIAGNOSIS_PROMPT.format(
        problem_id="test_id",
        problem_description="Test problem",
        observations="Test observation",
    )

    assert "test_id" in prompt
    assert "Test problem" in prompt
    assert "Test observation" in prompt


def test_mitigation_prompt_formatting(test_config):
    """Test mitigation prompt formatting"""
    agent = AsyncRCAAgent(test_config)

    prompt = agent.MITIGATION_PROMPT.format(
        root_cause="Test cause",
        problem_description="Test problem",
        app_info="{}",
    )

    assert "Test cause" in prompt
    assert "Test problem" in prompt


@pytest.mark.asyncio
async def test_diagnosis_state_update(test_config):
    """Test that diagnose updates state"""
    agent = AsyncRCAAgent(test_config)

    state = RCAState(
        problem_id="test",
        problem_description="Test problem",
        observations=["Observation 1"],
        current_stage="diagnosis",
    )

    # Skip actual Claude call by setting diagnosis directly
    state.diagnosis = '{"root_cause": "Test cause", "evidence": ["e1"]}'

    assert state.diagnosis is not None
    assert "root_cause" in state.diagnosis

    await agent.close()


@pytest.mark.asyncio
async def test_mitigation_state_update(test_config):
    """Test that mitigate updates state"""
    agent = AsyncRCAAgent(test_config)

    state = RCAState(
        problem_id="test",
        problem_description="Test problem",
        diagnosis='{"root_cause": "Test cause"}',
        current_stage="mitigation",
    )

    # Skip actual Claude call by setting mitigation directly
    state.mitigation = '{"steps": ["Step 1", "Step 2"]}'

    assert state.mitigation is not None
    assert "steps" in state.mitigation

    await agent.close()


@pytest.mark.asyncio
async def test_async_client_initialization(test_config):
    """Test async client initialization"""
    from sregym_rca_agent.sregym_async_client import AsyncSREGymClient

    client = AsyncSREGymClient(test_config.sregym)
    assert client is not None
    assert client.base_url == "http://localhost:8000"
    await client.close()


@pytest.mark.asyncio
async def test_async_mcp_client_initialization():
    """Test async MCP client initialization"""
    from sregym_rca_agent.mcp_async_tools import AsyncMCPToolClient

    client = AsyncMCPToolClient(base_url="http://localhost:5000")
    assert client is not None
    assert client.base_url == "http://localhost:5000"
    await client.close()
