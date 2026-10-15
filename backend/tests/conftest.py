"""Pytest configuration and global fixtures for EvoAcademy test suite.

Ensures that tests run deterministically with mock embeddings and do not
require internet access or downloading external machine learning weights.
"""

import os
import pytest

# Ensure offline deterministic mock embeddings and generator during testing
os.environ.setdefault("EVO_EMBEDDING_PROVIDER", "mock")
os.environ.setdefault("EVO_GENERATOR_PROVIDER", "mock")

# Force configuration to reflect mock embeddings and generator for standard test runs
from app.core.config import get_config, settings
settings.knowledge.embedding_provider = "mock"
settings.llm.provider = os.getenv("EVO_GENERATOR_PROVIDER", "mock")
