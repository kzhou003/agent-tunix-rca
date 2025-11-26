"""Main entry point for RCA agent"""

import asyncio
import logging
import sys

from .config import load_config
from .rca_agent import RCAAgent
from .rca_async_agent import AsyncRCAAgent

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


def main_sync():
    """Run the RCA agent synchronously"""
    try:
        config = load_config()
        logger.info(f"Starting RCA agent (sync) with config: {config.sregym.api_url}")

        agent = RCAAgent(config)
        state = agent.run()

        if state.error:
            logger.error(f"Agent failed: {state.error}")
            sys.exit(1)

        logger.info("RCA agent completed successfully")
        logger.info(f"Final state: {state}")

        agent.close()
        return 0

    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)


async def main_async():
    """Run the RCA agent asynchronously"""
    try:
        config = load_config()
        logger.info(f"Starting RCA agent (async) with config: {config.sregym.api_url}")

        agent = AsyncRCAAgent(config)
        state = await agent.run()

        if state.error:
            logger.error(f"Agent failed: {state.error}")
            await agent.close()
            sys.exit(1)

        logger.info("RCA agent completed successfully")
        logger.info(f"Final state: {state}")

        await agent.close()
        return 0

    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)


def main():
    """Run the RCA agent (defaults to async for better performance)"""
    return asyncio.run(main_async())


if __name__ == "__main__":
    sys.exit(main())
