"""Test configuration schemas and loading mechanics."""

from pathlib import Path
from app.core.config import SystemConfig, get_config


def test_default_config_instantiation() -> None:
    """Verify that SystemConfig initializes cleanly with default values."""
    config = SystemConfig()
    assert config.app.name == "Evolutionary Algorithm Mentor Surrogate"
    assert config.app.version == "0.1.0"
    assert config.router.default_intent == "WHAT_IS"
    assert "HOW_TO" in config.router.supported_intents
    assert config.mentor.code_dumping_allowed is False
    assert config.guardrails.factual_check_enabled is True


def test_load_config_from_yaml() -> None:
    """Verify that SystemConfig loads settings from configs/config.yaml if present."""
    config_file = Path("configs/config.yaml")
    if config_file.exists():
        cfg = get_config(config_file)
        assert cfg.app.name == "Evolutionary Algorithm Mentor Surrogate"
        assert cfg.router.confidence_threshold >= 0.0
        assert cfg.llm.provider in ("placeholder", "mock", "ollama")
