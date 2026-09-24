"""Application entry point for Evolutionary Algorithm Mentor Surrogate.

Initializes configuration, structured logging, and placeholder orchestration.
"""

import sys
from app.core.config import get_config
from app.core.logging import get_logger, setup_logging


def main() -> int:
    """Bootstraps the mentor surrogate runtime."""
    setup_logging()
    logger = get_logger("app.main")

    config = get_config()
    logger.info("Initializing %s v%s", config.app.name, config.app.version)
    logger.info("System mode: %s (debug=%s)", config.app.environment, config.app.debug)
    logger.info("Supported intents: %s", ", ".join(config.router.supported_intents))
    logger.info("Status: INITIAL SCAFFOLD - AI logic and providers deferred.")

    print(f"--- {config.app.name} v{config.app.version} ---")
    print("Repository scaffold initialized successfully.")
    print("Intelligence, retrieval, and model integrations will be implemented in subsequent phases.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
