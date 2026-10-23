"""Simple RCA example demonstrating agent capabilities"""

import json
import logging

from sregym_rca_agent.config import AgentConfig, LLMConfig, MCPConfig, SREGymConfig
from sregym_rca_agent.rca_agent import RCAAgent, RCAState

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def mock_rca_example():
    """Run a mock RCA example without connecting to actual SREGym"""
    logger.info("Starting mock RCA example")

    # Create a mock state
    state = RCAState(
        problem_id="test_pod_crash",
        problem_description="A critical pod in the application is crashing repeatedly",
        app_info={
            "name": "test-app",
            "services": ["api", "db", "cache"],
            "replicas": 3,
        },
        observations=[
            "Pod 'api-0' is in CrashLoopBackOff state",
            "Recent logs show: 'OutOfMemory' error",
            "Memory usage increased from 512MB to 2GB in 5 minutes",
            "No changes deployed in the last hour",
        ],
    )

    logger.info(f"Mock problem: {state.problem_id}")
    logger.info(f"Observations:\n" + "\n".join(state.observations))

    # Create minimal config
    config = AgentConfig(
        sregym=SREGymConfig(api_url="http://localhost:8000"),
        llm=LLMConfig(
            api_key="test-key",  # Won't be used in mock
            model="claude-3-5-sonnet-20241022",
        ),
        mcp=MCPConfig(),
        debug=True,
    )

    agent = RCAAgent(config)

    # Manually process the state through diagnosis step
    # (skipping actual Claude calls for this example)
    logger.info("\n=== DIAGNOSIS PHASE ===")
    diagnosis = {
        "root_cause": "Memory leak in API service causing OOM errors",
        "evidence": [
            "Pod consistently crashes with OutOfMemory error",
            "Memory usage doubled in short time frame",
            "Issue persists across pod restarts",
        ],
        "assumptions": [
            "No recent code changes, so issue is likely in dependencies",
            "Memory pressure indicates data accumulation",
        ],
    }

    state.diagnosis = json.dumps(diagnosis, indent=2)
    logger.info(f"Diagnosis:\n{state.diagnosis}")

    logger.info("\n=== MITIGATION PHASE ===")
    mitigation = {
        "steps": [
            "1. Increase memory limit for api-0 pod from 512Mi to 2Gi",
            "2. Add memory profiling to identify the exact leak source",
            "3. Review recent dependency updates for known memory issues",
            "4. Consider enabling memory limits with requests to prevent overshooting",
            "5. Monitor memory usage post-deployment to verify fix",
        ],
    }

    state.mitigation = json.dumps(mitigation, indent=2)
    logger.info(f"Mitigation Steps:\n{state.mitigation}")

    logger.info("\n=== SUMMARY ===")
    logger.info(f"Problem: {state.problem_id}")
    logger.info(f"Root Cause: {diagnosis['root_cause']}")
    logger.info("Mitigation steps have been generated and would be applied in actual SREGym")

    return state


def main():
    """Run the example"""
    state = mock_rca_example()
    logger.info("\nMock RCA example completed successfully!")


if __name__ == "__main__":
    main()
