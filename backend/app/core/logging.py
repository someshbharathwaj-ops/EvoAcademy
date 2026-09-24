"""Logging configuration utilities for the mentor surrogate system.

Configures structured logging based on YAML specifications with fallback
to Python standard logging.
"""

import logging
import logging.config
from pathlib import Path
import yaml


def setup_logging(config_path: str | Path = "configs/logging.yaml", default_level: int = logging.INFO) -> None:
    """Initialize logging configuration from file or standard defaults.

    Args:
        config_path: Path to the YAML logging configuration file.
        default_level: Default logging level if configuration file is absent.
    """
    path = Path(config_path)
    if path.exists():
        try:
            with open(path, "r", encoding="utf-8") as f:
                config_data = yaml.safe_load(f)
            logging.config.dictConfig(config_data)
            logging.getLogger(__name__).debug("Logging initialized from %s", path)
            return
        except Exception as e:
            logging.basicConfig(level=default_level)
            logging.getLogger(__name__).warning(
                "Failed to load logging config from %s: %s. Using basicConfig.", path, e
            )
    else:
        logging.basicConfig(
            level=default_level,
            format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
        )
        logging.getLogger(__name__).info("No logging config found at %s. Using default basicConfig.", path)


def get_logger(name: str) -> logging.Logger:
    """Obtain a namespaced logger instance.

    Args:
        name: Name of the component or module requesting the logger.

    Returns:
        Configured Logger instance.
    """
    return logging.getLogger(name)
