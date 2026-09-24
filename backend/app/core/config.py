"""Application configuration loader and typed schemas.

Loads settings from YAML configuration files and environment variables while
remaining strictly model/provider-agnostic.
"""

from pathlib import Path
from typing import Any
import yaml
from pydantic import BaseModel, Field


class AppSettings(BaseModel):
    """General application metadata and execution mode."""
    name: str = "Evolutionary Algorithm Mentor Surrogate"
    version: str = "0.1.0"
    environment: str = "development"
    debug: bool = True


class RouterSettings(BaseModel):
    """Intent classifier and routing thresholds."""
    default_intent: str = "WHAT_IS"
    confidence_threshold: float = 0.70
    supported_intents: list[str] = Field(
        default_factory=lambda: ["WHAT_IS", "CAN_I_USE", "HOW_TO"]
    )


class MentorSettings(BaseModel):
    """Pedagogical policy configurations."""
    default_policy: str = "pedagogical_first"
    code_dumping_allowed: bool = False
    require_algorithmic_formulation: bool = True
    max_guidance_depth: int = 3


class KnowledgeSettings(BaseModel):
    """Knowledge store and retrieval configuration."""
    base_dir: str = "knowledge_base"
    top_k_chunks: int = 5
    min_relevance_score: float = 0.65
    verify_citations: bool = True


class LLMSettings(BaseModel):
    """Provider-agnostic LLM configuration."""
    provider: str = "placeholder"
    model: str = "placeholder-model"
    temperature: float = 0.2
    max_tokens: int = 2048


class GuardrailSettings(BaseModel):
    """Factual, pedagogical, and code verification toggles."""
    factual_check_enabled: bool = True
    pedagogical_check_enabled: bool = True
    code_verification_enabled: bool = True
    strict_mode: bool = False


class EvaluationSettings(BaseModel):
    """Benchmark and evaluation metrics settings."""
    benchmark_dataset: str = "evaluation/datasets/questions.json"
    min_passing_score: float = 0.80


class SystemConfig(BaseModel):
    """Root configuration aggregator for the entire mentor system."""
    app: AppSettings = Field(default_factory=AppSettings)
    router: RouterSettings = Field(default_factory=RouterSettings)
    mentor: MentorSettings = Field(default_factory=MentorSettings)
    knowledge: KnowledgeSettings = Field(default_factory=KnowledgeSettings)
    llm: LLMSettings = Field(default_factory=LLMSettings)
    guardrails: GuardrailSettings = Field(default_factory=GuardrailSettings)
    evaluation: EvaluationSettings = Field(default_factory=EvaluationSettings)

    @classmethod
    def from_yaml(cls, path: str | Path = "configs/config.yaml") -> "SystemConfig":
        """Load configuration from a YAML file, falling back to defaults if missing.

        Args:
            path: Path to the YAML file.

        Returns:
            Validated SystemConfig instance.
        """
        config_path = Path(path)
        if not config_path.exists():
            return cls()

        with open(config_path, "r", encoding="utf-8") as f:
            data: dict[str, Any] = yaml.safe_load(f) or {}

        return cls(**data)


def get_config(path: str | Path = "configs/config.yaml") -> SystemConfig:
    """Convenience helper to load application configuration."""
    return SystemConfig.from_yaml(path)
