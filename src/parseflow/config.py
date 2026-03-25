"""Configuration for ParseFlow."""

from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass
class ParseFlowConfig:
    """Global configuration for ParseFlow parsers."""

    log_level: str = "INFO"
    max_repair_attempts: int = 3
    strict_mode: bool = False

    @classmethod
    def from_env(cls) -> ParseFlowConfig:
        """Load configuration from environment variables."""
        return cls(
            log_level=os.getenv("LOG_LEVEL", "INFO"),
            max_repair_attempts=int(os.getenv("MAX_REPAIR_ATTEMPTS", "3")),
            strict_mode=os.getenv("STRICT_MODE", "false").lower() == "true",
        )
