"""Unit tests for src/llm_provider.py."""

import os
import pytest
from unittest.mock import patch, MagicMock
from src.llm_provider import LLMProvider
from langchain_ollama import ChatOllama
from langchain_google_genai import ChatGoogleGenerativeAI


class TestLLMProvider:
    """Test cases for LLMProvider class."""

    def test_create_ollama_llm_default(self):
        """Test creating Ollama LLM with default parameters."""
        llm = LLMProvider.create_llm(provider="ollama")

        assert isinstance(llm, ChatOllama)
        assert llm.model in [os.getenv("OLLAMA_MODEL", "qwen3:8b")]
        assert llm.temperature == 0.7

    def test_create_ollama_llm_custom_params(self):
        """Test creating Ollama LLM with custom parameters."""
        llm = LLMProvider.create_llm(
            provider="ollama",
            model="custom-model",
            temperature=0.5,
            base_url="http://custom-host:11434"
        )

        assert isinstance(llm, ChatOllama)
        assert llm.model == "custom-model"
        assert llm.temperature == 0.5

    @patch.dict(os.environ, {"GOOGLE_API_KEY": "test_api_key_123"})
    def test_create_gemini_llm_default(self):
        """Test creating Gemini LLM with default parameters."""
        llm = LLMProvider.create_llm(provider="gemini")

        assert isinstance(llm, ChatGoogleGenerativeAI)
        # Gemini model names may have "models/" prefix
        assert "gemini" in llm.model.lower()
        assert llm.temperature == 0.7

    @patch.dict(os.environ, {"GOOGLE_API_KEY": "test_api_key_123"})
    def test_create_gemini_llm_custom_params(self):
        """Test creating Gemini LLM with custom parameters."""
        llm = LLMProvider.create_llm(
            provider="gemini",
            model="gemini-1.5-pro",
            temperature=0.3
        )

        assert isinstance(llm, ChatGoogleGenerativeAI)
        assert "gemini-1.5-pro" in llm.model
        assert llm.temperature == 0.3

    @patch.dict(os.environ, {}, clear=True)
    def test_create_gemini_llm_without_api_key(self):
        """Test creating Gemini LLM without API key raises error."""
        # Remove GOOGLE_API_KEY if it exists
        if "GOOGLE_API_KEY" in os.environ:
            del os.environ["GOOGLE_API_KEY"]

        with pytest.raises(ValueError, match="GOOGLE_API_KEY environment variable is required"):
            LLMProvider.create_llm(provider="gemini")

    def test_create_llm_unsupported_provider(self):
        """Test creating LLM with unsupported provider."""
        with pytest.raises(ValueError, match="Unsupported LLM provider"):
            LLMProvider.create_llm(provider="unsupported")

    def test_create_ollama_llm_uses_env_variables(self):
        """Test Ollama LLM creation uses environment variables."""
        with patch.dict(os.environ, {
            "OLLAMA_MODEL": "env-model",
            "OLLAMA_HOST": "http://env-host:11434"
        }):
            llm = LLMProvider.create_llm(provider="ollama")

            assert isinstance(llm, ChatOllama)
            assert llm.model == "env-model"

    @patch.dict(os.environ, {
        "GOOGLE_API_KEY": "test_key",
        "GEMINI_MODEL": "gemini-1.5-flash"
    })
    def test_create_gemini_llm_uses_env_variables(self):
        """Test Gemini LLM creation uses environment variables."""
        llm = LLMProvider.create_llm(provider="gemini")

        assert isinstance(llm, ChatGoogleGenerativeAI)
        assert "gemini-1.5-flash" in llm.model

    def test_create_ollama_llm_with_additional_kwargs(self):
        """Test creating Ollama LLM with additional kwargs."""
        llm = LLMProvider.create_llm(
            provider="ollama",
            model="test-model",
            temperature=0.8,
            base_url="http://localhost:11434"
        )

        assert isinstance(llm, ChatOllama)
        assert llm.model == "test-model"
        assert llm.temperature == 0.8

    @patch.dict(os.environ, {"GOOGLE_API_KEY": "test_key"})
    def test_create_gemini_llm_with_kwargs(self):
        """Test creating Gemini LLM with additional kwargs."""
        llm = LLMProvider.create_llm(
            provider="gemini",
            model="gemini-pro",
            temperature=0.9
        )

        assert isinstance(llm, ChatGoogleGenerativeAI)
        assert "gemini-pro" in llm.model
        assert llm.temperature == 0.9

    def test_create_llm_provider_case_sensitive(self):
        """Test that provider names are case-sensitive."""
        with pytest.raises(ValueError, match="Unsupported LLM provider"):
            LLMProvider.create_llm(provider="Ollama")

        with pytest.raises(ValueError, match="Unsupported LLM provider"):
            LLMProvider.create_llm(provider="GEMINI")
