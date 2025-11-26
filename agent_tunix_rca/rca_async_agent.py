"""Async RCA Agent implementation using Claude and asyncio"""

import asyncio
import json
import logging
from typing import Any, Optional

from anthropic import Anthropic
from pydantic import BaseModel, Field

from .config import AgentConfig
from .mcp_async_tools import AsyncMCPToolClient
from .sregym_async_client import AsyncSREGymClient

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


class AsyncRCAAgent:
    """Async Root Cause Analysis Agent for SREGym"""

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
        self.sregym_client = AsyncSREGymClient(config.sregym)
        self.mcp_tools = AsyncMCPToolClient()
        self.conversation_history = []

        if config.debug:
            logging.basicConfig(level=logging.DEBUG)

    def _query_claude(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Query Claude with conversation history (sync method for now)

        Note: Using sync Anthropic client. For full async, wrap in executor or use
        anthropic-async when available.
        """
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

    async def initialize(self) -> RCAState:
        """Initialize and get problem context"""
        state = RCAState(current_stage="initialization")

        try:
            # Fetch problem and app info concurrently
            problem_task = self.sregym_client.get_problem()
            app_task = self.sregym_client.get_app()

            problem_data, app_data = await asyncio.gather(problem_task, app_task)

            state.problem_id = problem_data.get("problem_id")
            state.problem_description = problem_data.get("description", "")
            state.app_info = app_data

            logger.info(f"Initialized with problem: {state.problem_id}")
            state.current_stage = "diagnosis"

        except Exception as e:
            state.error = str(e)
            logger.error(f"Initialization failed: {e}")

        return state

    async def observe_system(self, state: RCAState) -> RCAState:
        """Gather observations about the system (concurrent)"""
        state.observations = []

        try:
            # Run kubectl and prometheus queries concurrently
            kubectl_pods_task = self.mcp_tools.run_kubectl("get pods -o json")
            kubectl_events_task = self.mcp_tools.run_kubectl("get events -o json")
            prometheus_task = self.mcp_tools.query_prometheus("node_memory_MemAvailable_bytes")

            try:
                # Gather all observations concurrently
                pod_output, events_output, metrics = await asyncio.gather(
                    kubectl_pods_task,
                    kubectl_events_task,
                    prometheus_task,
                    return_exceptions=True,
                )

                # Handle individual failures gracefully
                if not isinstance(pod_output, Exception):
                    state.observations.append(f"Pod status:\n{pod_output[:500]}")
                else:
                    logger.debug(f"Pod query failed: {pod_output}")

                if not isinstance(events_output, Exception):
                    state.observations.append(f"Recent events:\n{events_output[:500]}")
                else:
                    logger.debug(f"Events query failed: {events_output}")

                if not isinstance(metrics, Exception):
                    state.observations.append(f"Available memory: {metrics}")
                else:
                    logger.debug(f"Prometheus query failed: {metrics}")

            except Exception as e:
                logger.debug(f"Error during concurrent observation gathering: {e}")

            logger.info(f"Gathered {len(state.observations)} observations")

        except Exception as e:
            state.error = f"Observation gathering failed: {e}"
            logger.error(state.error)

        return state

    async def diagnose(self, state: RCAState) -> RCAState:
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

            # Submit diagnosis to SREGym asynchronously
            try:
                await self.sregym_client.submit_diagnosis(state.diagnosis)
                logger.info("Diagnosis submitted to SREGym")
            except Exception as e:
                logger.warning(f"Could not submit diagnosis: {e}")

        except Exception as e:
            state.error = f"Diagnosis failed: {e}"
            logger.error(state.error)

        return state

    async def mitigate(self, state: RCAState) -> RCAState:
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

            # Submit mitigation to SREGym asynchronously
            try:
                await self.sregym_client.submit_mitigation(state.mitigation)
                logger.info("Mitigation submitted to SREGym")
            except Exception as e:
                logger.warning(f"Could not submit mitigation: {e}")

        except Exception as e:
            state.error = f"Mitigation failed: {e}"
            logger.error(state.error)

        return state

    async def run(self) -> RCAState:
        """Execute the full RCA workflow"""
        logger.info("Starting async RCA workflow")

        # Initialize
        state = await self.initialize()
        if state.error:
            return state

        # Observe
        state = await self.observe_system(state)
        if state.error:
            return state

        # Diagnose
        state = await self.diagnose(state)
        if state.error:
            return state

        # Mitigate
        state = await self.mitigate(state)

        logger.info("Async RCA workflow completed")
        return state

    async def close(self) -> None:
        """Clean up resources"""
        await self.sregym_client.close()
        await self.mcp_tools.close()
