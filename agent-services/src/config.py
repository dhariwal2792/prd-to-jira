"""Configuration management for PRD to JIRA converter."""

import json
import os
from pathlib import Path
from typing import Optional, Dict, Any
from dataclasses import dataclass, asdict


@dataclass
class Config:
    """Application configuration."""

    # LLM Provider settings
    llm_provider: str = os.getenv("LLM_PROVIDER", "ollama")  # "ollama" or "gemini"

    # Ollama settings
    ollama_host: str = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    ollama_model: str = os.getenv("OLLAMA_MODEL", "qwen3:8b")

    # Gemini settings
    gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-pro")
    google_api_key: Optional[str] = os.getenv("GOOGLE_API_KEY")

    # Common LLM settings
    temperature: float = float(os.getenv("LLM_TEMPERATURE", "0.7"))
    max_tokens: int = int(os.getenv("LLM_MAX_TOKENS", "4096"))

    # JIRA-specific settings
    default_epic_prefix: str = "EPIC"
    default_story_prefix: str = "STORY"
    include_acceptance_criteria: bool = True
    include_story_points: bool = True

    # Prompt customization
    custom_prompt: Optional[str] = None

    @classmethod
    def load(cls, config_path: Optional[str] = None) -> 'Config':
        """Load configuration from file.

        Args:
            config_path: Path to JSON configuration file

        Returns:
            Config instance
        """
        if not config_path:
            return cls()

        path = Path(config_path)
        if not path.exists():
            raise FileNotFoundError(f"Configuration file not found: {config_path}")

        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})

    def save(self, config_path: str) -> None:
        """Save configuration to file.

        Args:
            config_path: Path to save configuration JSON file
        """
        path = Path(config_path)
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(asdict(self), f, indent=2)

    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary.

        Returns:
            Dictionary representation of configuration
        """
        return asdict(self)
