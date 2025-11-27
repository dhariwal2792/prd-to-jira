"""Unit tests for src/llm_client.py."""

import json
import pytest
from unittest.mock import Mock, patch, MagicMock
from src.llm_client import LLMClient
from src.config import Config


class TestLLMClient:
    """Test cases for LLMClient class."""

    def test_init_with_ollama(self):
        """Test initialization with Ollama provider."""
        config = Config(
            llm_provider="ollama",
            ollama_model="test-model",
            ollama_host="http://localhost:11434"
        )

        client = LLMClient(config)

        assert client.config == config
        assert client.llm is not None

    @patch.dict('os.environ', {'GOOGLE_API_KEY': 'test_key'})
    def test_init_with_gemini(self):
        """Test initialization with Gemini provider."""
        config = Config(
            llm_provider="gemini",
            gemini_model="gemini-pro"
        )

        client = LLMClient(config)

        assert client.config == config
        assert client.llm is not None

    def test_init_with_default_provider(self):
        """Test initialization with unknown provider defaults to Ollama."""
        config = Config(llm_provider="unknown")

        client = LLMClient(config)

        assert client.llm is not None

    @patch('src.llm_client.LLMProvider.create_llm')
    def test_generate_jira_structure_success(self, mock_create_llm):
        """Test successful JIRA structure generation."""
        config = Config()

        mock_llm = Mock()
        mock_response = Mock()
        mock_response.content = json.dumps({
            "project_name": "Test Project",
            "project_description": "Test Description",
            "project_key": "TEST",
            "epics": [
                {
                    "title": "Epic 1",
                    "description": "Epic description",
                    "stories": [
                        {
                            "title": "Story 1",
                            "description": "Story description",
                            "priority": "High",
                            "story_points": 5
                        }
                    ]
                }
            ]
        })
        mock_llm.invoke.return_value = mock_response
        mock_create_llm.return_value = mock_llm

        client = LLMClient(config)
        result = client.generate_jira_structure("Test PRD content", config)

        assert result["project_name"] == "Test Project"
        assert len(result["epics"]) == 1
        assert result["epics"][0]["title"] == "Epic 1"

    @patch('src.llm_client.LLMProvider.create_llm')
    def test_generate_jira_structure_with_markdown(self, mock_create_llm):
        """Test JIRA generation with markdown-wrapped response."""
        config = Config()

        mock_llm = Mock()
        mock_response = Mock()
        mock_response.content = '''```json
{
    "project_name": "Test",
    "epics": []
}
```'''
        mock_llm.invoke.return_value = mock_response
        mock_create_llm.return_value = mock_llm

        client = LLMClient(config)
        result = client.generate_jira_structure("Test PRD", config)

        assert result["project_name"] == "Test"

    @patch('src.llm_client.LLMProvider.create_llm')
    def test_generate_jira_structure_empty_response(self, mock_create_llm):
        """Test handling of empty LLM response."""
        config = Config()

        mock_llm = Mock()
        mock_response = Mock()
        mock_response.content = ""
        mock_llm.invoke.return_value = mock_response
        mock_create_llm.return_value = mock_llm

        client = LLMClient(config)

        with pytest.raises(Exception, match="Failed to generate JIRA structure"):
            client.generate_jira_structure("Test PRD", config)

    @patch('src.llm_client.LLMProvider.create_llm')
    def test_generate_jira_structure_invalid_json(self, mock_create_llm):
        """Test handling of invalid JSON response."""
        config = Config()

        mock_llm = Mock()
        mock_response = Mock()
        mock_response.content = "This is not valid JSON"
        mock_llm.invoke.return_value = mock_response
        mock_create_llm.return_value = mock_llm

        client = LLMClient(config)

        with pytest.raises(Exception, match="Failed to generate JIRA structure"):
            client.generate_jira_structure("Test PRD", config)

    @patch('src.llm_client.LLMProvider.create_llm')
    def test_generate_jira_structure_llm_error(self, mock_create_llm):
        """Test handling of LLM invocation error."""
        config = Config()

        mock_llm = Mock()
        mock_llm.invoke.side_effect = Exception("LLM Error")
        mock_create_llm.return_value = mock_llm

        client = LLMClient(config)

        with pytest.raises(Exception, match="Failed to generate JIRA structure"):
            client.generate_jira_structure("Test PRD", config)

    def test_build_prompt_default(self):
        """Test building default prompt."""
        config = Config()
        client = LLMClient(config)

        prompt = client._build_prompt("Test PRD content", config)

        assert "Test PRD content" in prompt
        assert "Product Requirements Document" in prompt
        assert "valid JSON" in prompt
        assert "epics" in prompt

    def test_build_prompt_custom(self):
        """Test building custom prompt."""
        config = Config(custom_prompt="Custom prompt with {prd_content}")
        client = LLMClient(config)

        prompt = client._build_prompt("Test PRD", config)

        assert prompt == "Custom prompt with Test PRD"

    def test_build_prompt_with_acceptance_criteria(self):
        """Test prompt includes acceptance criteria when enabled."""
        config = Config(include_acceptance_criteria=True)
        client = LLMClient(config)

        prompt = client._build_prompt("Test PRD", config)

        assert "acceptance criteria" in prompt.lower()
        assert "Given-When-Then" in prompt

    def test_build_prompt_without_acceptance_criteria(self):
        """Test prompt excludes acceptance criteria when disabled."""
        config = Config(include_acceptance_criteria=False)
        client = LLMClient(config)

        prompt = client._build_prompt("Test PRD", config)

        # Should not have the detailed acceptance criteria instruction
        assert "Given-When-Then" not in prompt

    def test_build_prompt_with_story_points(self):
        """Test prompt includes story points when enabled."""
        config = Config(include_story_points=True)
        client = LLMClient(config)

        prompt = client._build_prompt("Test PRD", config)

        assert "story_points" in prompt
        assert "story points" in prompt.lower()

    def test_build_prompt_without_story_points(self):
        """Test prompt excludes story points when disabled."""
        config = Config(include_story_points=False)
        client = LLMClient(config)

        prompt = client._build_prompt("Test PRD", config)

        # Should not have story points estimation instruction
        assert "Estimate story points" not in prompt

    def test_parse_response_valid_json(self):
        """Test parsing valid JSON response."""
        client = LLMClient(Config())

        response = '{"project_name": "Test", "epics": []}'
        result = client._parse_response(response)

        assert result["project_name"] == "Test"

    def test_parse_response_with_text_before_json(self):
        """Test parsing JSON with text before it."""
        client = LLMClient(Config())

        response = 'Here is the structure: {"project_name": "Test", "epics": []}'
        result = client._parse_response(response)

        assert result["project_name"] == "Test"

    def test_parse_response_with_text_after_json(self):
        """Test parsing JSON with text after it."""
        client = LLMClient(Config())

        response = '{"project_name": "Test", "epics": []} - done'
        result = client._parse_response(response)

        assert result["project_name"] == "Test"

    def test_parse_response_invalid_format(self):
        """Test parsing response that cannot be converted to JSON."""
        client = LLMClient(Config())

        response = "No JSON here at all"

        with pytest.raises(ValueError, match="Failed to parse LLM response"):
            client._parse_response(response)

    def test_parse_response_with_nested_braces(self):
        """Test parsing JSON with nested braces."""
        client = LLMClient(Config())

        response = '{"data": {"nested": {"deep": "value"}}, "epics": []}'
        result = client._parse_response(response)

        assert result["data"]["nested"]["deep"] == "value"

    @patch('src.llm_client.LLMProvider.create_llm')
    @patch('builtins.print')
    def test_generate_jira_structure_debug_output(self, mock_print, mock_create_llm):
        """Test that debug output is printed."""
        config = Config(llm_provider="ollama")

        mock_llm = Mock()
        mock_response = Mock()
        mock_response.content = '{"project_name": "Test", "epics": []}'
        mock_llm.invoke.return_value = mock_response
        mock_create_llm.return_value = mock_llm

        client = LLMClient(config)
        client.generate_jira_structure("Test PRD", config)

        # Verify debug prints were called
        assert mock_print.call_count >= 2  # Should print provider and response info
