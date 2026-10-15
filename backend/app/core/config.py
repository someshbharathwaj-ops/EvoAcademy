"""Application configuration loader and typed schemas.

Loads settings from YAML configuration files and environment variables while
remaining strictly model/provider-agnostic.
"""

import os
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
    persist_dir: str = "data/chroma_db"
    collection_name: str = "evolutionary_knowledge"
    top_k_chunks: int = 5
    min_relevance_score: float = 0.65
    verify_citations: bool = True
    embedding_provider: str = "local"
    embedding_model: str = "all-MiniLM-L6-v2"
    embedding_dimension: int = 384
    chunk_size_tokens: int = 400
    chunk_overlap_tokens: int = 60

    # Phase 7: Hybrid Retrieval settings
    retrieval_mode: str = "hybrid"  # "dense", "bm25", "hybrid"
    bm25_persist_path: str = "data/bm25/bm25_index.json"
    dense_candidate_k: int = 10
    bm25_candidate_k: int = 10
    rrf_k: int = 60
    dense_weight: float = 1.0
    bm25_weight: float = 1.0


class LLMSettings(BaseModel):
    """Provider-agnostic LLM configuration."""
    provider: str = "mock"
    model: str = "qwen3:8b"
    base_url: str = "http://127.0.0.1:11434"
    temperature: float = 0.2
    max_tokens: int = 2048
    timeout_seconds: float = 60.0
    retry_attempts: int = 2
    retry_backoff_factor: float = 1.5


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
        data: dict[str, Any] = {}
        if config_path.exists():
            with open(config_path, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f) or {}

        # Allow environment variable overrides for test and offline isolation
        env_emb_provider = os.getenv("EVO_EMBEDDING_PROVIDER")
        if env_emb_provider:
            if "knowledge" not in data:
                data["knowledge"] = {}
            data["knowledge"]["embedding_provider"] = env_emb_provider

        # LLM and generator environment variable overrides
        env_llm_provider = os.getenv("EVO_LLM_PROVIDER") or os.getenv("EVO_GENERATOR_PROVIDER")
        if env_llm_provider:
            if "llm" not in data:
                data["llm"] = {}
            data["llm"]["provider"] = env_llm_provider

        env_llm_model = os.getenv("EVO_LLM_MODEL") or os.getenv("EVO_OLLAMA_MODEL")
        if env_llm_model:
            if "llm" not in data:
                data["llm"] = {}
            data["llm"]["model"] = env_llm_model

        env_base_url = os.getenv("EVO_OLLAMA_BASE_URL")
        if env_base_url:
            if "llm" not in data:
                data["llm"] = {}
            data["llm"]["base_url"] = env_base_url

        env_timeout = os.getenv("EVO_LLM_TIMEOUT")
        if env_timeout:
            if "llm" not in data:
                data["llm"] = {}
            try:
                data["llm"]["timeout_seconds"] = float(env_timeout)
            except ValueError:
                pass

        return cls(**data)


def get_config(path: str | Path = "configs/config.yaml") -> SystemConfig:
    """Convenience helper to load application configuration."""
    return SystemConfig.from_yaml(path)


settings: SystemConfig = get_config()

