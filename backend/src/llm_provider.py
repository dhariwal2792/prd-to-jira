"""LLM Provider abstraction layer for multi-LLM support."""

import os
from typing import Optional, Literal
from langchain_ollama import ChatOllama
from langchain_google_genai import ChatGoogleGenerativeAI


class LLMProvider:
    """Factory class for creating LLM instances based on provider type."""

    @staticmethod
    def create_llm(
        provider: Literal["ollama", "gemini"] = "ollama",
        model: Optional[str] = None,
        temperature: float = 0.7,
        **kwargs
    ):
        """Create an LLM instance based on the specified provider.

        Args:
            provider: The LLM provider to use ("ollama" or "gemini")
            model: Model name (provider-specific)
            temperature: Temperature for generation
            **kwargs: Additional provider-specific arguments

        Returns:
            An initialized LLM instance

        Raises:
            ValueError: If provider is not supported
        """
        if provider == "ollama":
            return LLMProvider._create_ollama_llm(model, temperature, **kwargs)
        elif provider == "gemini":
            return LLMProvider._create_gemini_llm(model, temperature, **kwargs)
        else:
            raise ValueError(
                f"Unsupported LLM provider: {provider}. "
                f"Supported providers: ollama, gemini"
            )

    @staticmethod
    def _create_ollama_llm(
        model: Optional[str] = None,
        temperature: float = 0.7,
        **kwargs
    ) -> ChatOllama:
        """Create an Ollama LLM instance.

        Args:
            model: Ollama model name (default: from env or "qwen3:8b")
            temperature: Temperature for generation
            **kwargs: Additional arguments (base_url, etc.)

        Returns:
            ChatOllama instance
        """
        model_name = model or os.getenv("OLLAMA_MODEL", "qwen3:8b")
        base_url = kwargs.get("base_url") or os.getenv("OLLAMA_HOST", "http://localhost:11434")

        return ChatOllama(
            model=model_name,
            base_url=base_url,
            temperature=temperature
        )

    @staticmethod
    def _create_gemini_llm(
        model: Optional[str] = None,
        temperature: float = 0.7,
        **kwargs
    ) -> ChatGoogleGenerativeAI:
        """Create a Gemini LLM instance.

        Args:
            model: Gemini model name (default: from env or "gemini-1.5-pro")
            temperature: Temperature for generation
            **kwargs: Additional arguments

        Returns:
            ChatGoogleGenerativeAI instance

        Raises:
            ValueError: If GOOGLE_API_KEY is not set
        """
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError(
                "GOOGLE_API_KEY environment variable is required for Gemini provider. "
                "Please set it in your .env file."
            )

        model_name = model or os.getenv("GEMINI_MODEL", "gemini-pro")

        return ChatGoogleGenerativeAI(
            model=model_name,
            google_api_key=api_key,
            temperature=temperature,
            **kwargs
        )
