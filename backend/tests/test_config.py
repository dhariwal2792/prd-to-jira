"""Unit tests for src/config.py."""

import json
import os
import tempfile
from pathlib import Path
import pytest
from src.config import Config


class TestConfig:
    """Test cases for Config class."""

    def test_default_config(self):
        """Test default configuration values."""
        config = Config()

        assert config.llm_provider in ["ollama", "gemini"]
        assert config.ollama_host == os.getenv("OLLAMA_HOST", "http://localhost:11434")
        assert config.ollama_model == os.getenv("OLLAMA_MODEL", "qwen3:8b")
        # Check that gemini_model is set (could be env var or default)
        assert config.gemini_model is not None
        assert config.temperature == float(os.getenv("LLM_TEMPERATURE", "0.7"))
        assert config.max_tokens == int(os.getenv("LLM_MAX_TOKENS", "4096"))
        assert config.default_epic_prefix == "EPIC"
        assert config.default_story_prefix == "STORY"
        assert config.include_acceptance_criteria is True
        assert config.include_story_points is True
        assert config.custom_prompt is None

    def test_config_with_custom_values(self):
        """Test config with custom values."""
        config = Config(
            llm_provider="gemini",
            ollama_host="http://custom-host:11434",
            ollama_model="custom-model",
            gemini_model="gemini-1.5-pro",
            temperature=0.5,
            max_tokens=2048,
            include_acceptance_criteria=False,
            include_story_points=False,
            custom_prompt="Custom prompt {prd_content}"
        )

        assert config.llm_provider == "gemini"
        assert config.ollama_host == "http://custom-host:11434"
        assert config.ollama_model == "custom-model"
        assert config.gemini_model == "gemini-1.5-pro"
        assert config.temperature == 0.5
        assert config.max_tokens == 2048
        assert config.include_acceptance_criteria is False
        assert config.include_story_points is False
        assert config.custom_prompt == "Custom prompt {prd_content}"

    def test_load_config_from_file(self):
        """Test loading config from JSON file."""
        config_data = {
            "llm_provider": "gemini",
            "ollama_model": "test-model",
            "temperature": 0.3,
            "max_tokens": 1024,
            "include_acceptance_criteria": False
        }

        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(config_data, f)
            temp_path = f.name

        try:
            config = Config.load(temp_path)
            assert config.llm_provider == "gemini"
            assert config.ollama_model == "test-model"
            assert config.temperature == 0.3
            assert config.max_tokens == 1024
            assert config.include_acceptance_criteria is False
        finally:
            os.unlink(temp_path)

    def test_load_config_file_not_found(self):
        """Test loading config from non-existent file."""
        with pytest.raises(FileNotFoundError):
            Config.load("/nonexistent/path/config.json")

    def test_load_config_with_none_path(self):
        """Test loading config with None path returns default config."""
        config = Config.load(None)
        assert isinstance(config, Config)
        assert config.llm_provider in ["ollama", "gemini"]

    def test_save_config(self):
        """Test saving config to file."""
        config = Config(
            llm_provider="gemini",
            temperature=0.5,
            max_tokens=2048
        )

        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            temp_path = f.name

        try:
            config.save(temp_path)

            # Load and verify
            with open(temp_path, 'r') as f:
                loaded_data = json.load(f)

            assert loaded_data["llm_provider"] == "gemini"
            assert loaded_data["temperature"] == 0.5
            assert loaded_data["max_tokens"] == 2048
        finally:
            os.unlink(temp_path)

    def test_to_dict(self):
        """Test converting config to dictionary."""
        config = Config(
            llm_provider="ollama",
            temperature=0.7,
            max_tokens=4096
        )

        config_dict = config.to_dict()

        assert isinstance(config_dict, dict)
        assert config_dict["llm_provider"] == "ollama"
        assert config_dict["temperature"] == 0.7
        assert config_dict["max_tokens"] == 4096
        assert "include_acceptance_criteria" in config_dict
        assert "include_story_points" in config_dict

    def test_config_with_google_api_key(self):
        """Test config with Google API key."""
        api_key = "test_api_key_12345"
        config = Config(google_api_key=api_key)

        assert config.google_api_key == api_key

    def test_config_load_with_invalid_fields(self):
        """Test loading config with invalid/extra fields."""
        config_data = {
            "llm_provider": "ollama",
            "temperature": 0.5,
            "invalid_field": "should_be_ignored"
        }

        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(config_data, f)
            temp_path = f.name

        try:
            config = Config.load(temp_path)
            assert config.llm_provider == "ollama"
            assert config.temperature == 0.5
            # Invalid field should be ignored
            assert not hasattr(config, "invalid_field")
        finally:
            os.unlink(temp_path)
