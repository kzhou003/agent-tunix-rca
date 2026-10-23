"""Core RCA Agent implementation using Claude and LangGraph"""

import json
import logging
from typing import Any, Optional

from anthropic import Anthropic
from langgraph.graph import StateGraph
from pydantic import BaseModel, Field

from .config import AgentConfig
from .mcp_tools import MCPToolClient
from .sregym_client import SREGymClient

logger = logging.getLogger(__name__)


class RCAState(BaseModel):
    """State for RCA workflow"""

    problem_id: Optional[str] = None
    problem_description: Optional[str] = None
    app_info: Optional[dict[str, Any]] = None
    observations: list[str] = Field(default_factory=list)
    diagnosis: Optional[str] = None
    mitigation: Optional[str] = None
    current_stage: str = "initialization"
    error: Optional[str] = None


class RCAAgent:
    """Root Cause Analysis Agent for SREGym"""

    DIAGNOSIS_PROMPT = """You are a Site Reliability Engineer tasked with diagnosing system failures.

Based on the following information about the problem and observations, provide your diagnosis:

Problem ID: {problem_id}
Problem Description: {problem_description}

Current Observations:
{observations}

Provide a concise diagnosis that identifies:
1. The root cause of the issue
2. Key evidence supporting your diagnosis
3. Any assumptions you're making

Format your response as a JSON object with keys: "root_cause", "evidence", "assumptions"."""

    MITIGATION_PROMPT = """You are a Site Reliability Engineer tasked with mitigating system failures.

Based on your diagnosis and the current system state, provide mitigation steps:

Root Cause: {root_cause}
Problem: {problem_description}
Current State: {app_info}

Provide specific, actionable mitigation steps. Format your response as a JSON object with key "steps" containing a list of remediation steps.
Each step should be executable and clearly describe what action to take."""

    def __init__(self, config: AgentConfig):
        self.config = config
        self.client = Anthropic(api_key=config.llm.api_key)
        self.sregym_client = SREGymClient(config.sregym)
        self.mcp_tools = MCPToolClient()
        self.conversation_history = []

        if config.debug:
            logging.basicConfig(level=logging.DEBUG)

    def _query_claude(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Query Claude with conversation history"""
        self.conversation_history.append({"role": "user", "content": prompt})

        response = self.client.messages.create(
            model=self.config.llm.model,
            max_tokens=self.config.llm.max_tokens,
            system=system_prompt or "You are a helpful SRE assistant.",
            messages=self.conversation_history,
        )

        assistant_message = response.content[0].text
        self.conversation_history.append({"role": "assistant", "content": assistant_message})

        return assistant_message

    def initialize(self) -> RCAState:
        """Initialize and get problem context"""
        state = RCAState(current_stage="initialization")

        try:
            # Get problem information
            problem_data = self.sregym_client.get_problem()
            state.problem_id = problem_data.get("problem_id")
            state.problem_description = problem_data.get("description", "")

            # Get app information
            app_data = self.sregym_client.get_app()
            state.app_info = app_data

            logger.info(f"Initialized with problem: {state.problem_id}")
            state.current_stage = "diagnosis"

        except Exception as e:
            state.error = str(e)
            logger.error(f"Initialization failed: {e}")

        return state

    def observe_system(self, state: RCAState) -> RCAState:
        """Gather observations about the system"""
        state.observations = []

        try:
            # Get pod status
            pod_output = self.mcp_tools.run_kubectl("get pods -o json")
            state.observations.append(f"Pod status:\n{pod_output[:500]}")

            # Get events
            events_output = self.mcp_tools.run_kubectl("get events -o json")
            state.observations.append(f"Recent events:\n{events_output[:500]}")

            # Get resource usage (if Prometheus available)
            try:
                metrics = self.mcp_tools.query_prometheus("node_memory_MemAvailable_bytes")
                state.observations.append(f"Available memory: {metrics}")
            except Exception as e:
                logger.debug(f"Could not query Prometheus: {e}")

            logger.info(f"Gathered {len(state.observations)} observations")

        except Exception as e:
            state.error = f"Observation gathering failed: {e}"
            logger.error(state.error)

        return state

    def diagnose(self, state: RCAState) -> RCAState:
        """Perform diagnosis using Claude"""
        state.current_stage = "diagnosis"

        try:
            prompt = self.DIAGNOSIS_PROMPT.format(
                problem_id=state.problem_id,
                problem_description=state.problem_description or "Unknown",
                observations="\n".join(state.observations),
            )

            response = self._query_claude(prompt)

            # Try to parse as JSON
            try:
                diagnosis_json = json.loads(response)
                state.diagnosis = json.dumps(diagnosis_json, indent=2)
            except json.JSONDecodeError:
                state.diagnosis = response

            logger.info("Diagnosis completed")

            # Submit diagnosis to SREGym
            try:
                self.sregym_client.submit_diagnosis(state.diagnosis)
                logger.info("Diagnosis submitted to SREGym")
            except Exception as e:
                logger.warning(f"Could not submit diagnosis: {e}")

        except Exception as e:
            state.error = f"Diagnosis failed: {e}"
            logger.error(state.error)

        return state

    def mitigate(self, state: RCAState) -> RCAState:
        """Generate and apply mitigation steps"""
        state.current_stage = "mitigation"

        try:
            diagnosis_text = state.diagnosis or "Unknown root cause"

            prompt = self.MITIGATION_PROMPT.format(
                root_cause=diagnosis_text,
                problem_description=state.problem_description or "Unknown",
                app_info=json.dumps(state.app_info or {}),
            )

            response = self._query_claude(prompt)

            # Try to parse as JSON
            try:
                mitigation_json = json.loads(response)
                state.mitigation = json.dumps(mitigation_json, indent=2)
            except json.JSONDecodeError:
                state.mitigation = response

            logger.info("Mitigation steps generated")

            # Submit mitigation to SREGym
            try:
                self.sregym_client.submit_mitigation(state.mitigation)
                logger.info("Mitigation submitted to SREGym")
            except Exception as e:
                logger.warning(f"Could not submit mitigation: {e}")

        except Exception as e:
            state.error = f"Mitigation failed: {e}"
            logger.error(state.error)

        return state

    def run(self) -> RCAState:
        """Execute the full RCA workflow"""
        logger.info("Starting RCA workflow")

        # Initialize
        state = self.initialize()
        if state.error:
            return state

        # Observe
        state = self.observe_system(state)
        if state.error:
            return state

        # Diagnose
        state = self.diagnose(state)
        if state.error:
            return state

        # Mitigate
        state = self.mitigate(state)

        logger.info("RCA workflow completed")
        return state

    def close(self) -> None:
        """Clean up resources"""
        self.sregym_client.close()
