"""Unit tests for src/ollama_client.py."""

import json
import pytest
import requests
from unittest.mock import patch, MagicMock
from src.ollama_client import OllamaClient
from src.config import Config


class TestOllamaClient:
    """Test cases for OllamaClient class."""

    def test_init_default(self):
        """Test OllamaClient initialization with defaults."""
        client = OllamaClient()

        assert client.host == "http://localhost:11434"
        assert client.model == "qwen3:8b"
        assert client.api_url == "http://localhost:11434/api/generate"

    def test_init_custom(self):
        """Test OllamaClient initialization with custom values."""
        client = OllamaClient(host="http://custom:8080", model="custom-model")

        assert client.host == "http://custom:8080"
        assert client.model == "custom-model"
        assert client.api_url == "http://custom:8080/api/generate"

    def test_init_strips_trailing_slash(self):
        """Test that trailing slash is stripped from host."""
        client = OllamaClient(host="http://localhost:11434/")

        assert client.host == "http://localhost:11434"

    @patch('src.ollama_client.requests.post')
    def test_generate_jira_structure_success(self, mock_post):
        """Test successful JIRA structure generation."""
        client = OllamaClient()
        config = Config()

        mock_response = MagicMock()
        mock_response.json.return_value = {
            'response': json.dumps({
                "project_name": "Test Project",
                "epics": [
                    {
                        "title": "Epic 1",
                        "stories": [
                            {"title": "Story 1", "description": "Desc"}
                        ]
                    }
                ]
            })
        }
        mock_post.return_value = mock_response

        result = client.generate_jira_structure("Test PRD", config)

        assert result["project_name"] == "Test Project"
        assert len(result["epics"]) == 1
        mock_post.assert_called_once()

    @patch('src.ollama_client.requests.post')
    def test_call_ollama_connection_error(self, mock_post):
        """Test handling of connection error."""
        client = OllamaClient()
        config = Config()

        mock_post.side_effect = requests.exceptions.ConnectionError()

        with pytest.raises(Exception, match="Cannot connect to Ollama"):
            client._call_ollama("test prompt", config)

    @patch('src.ollama_client.requests.post')
    def test_call_ollama_timeout_error(self, mock_post):
        """Test handling of timeout error."""
        client = OllamaClient()
        config = Config()

        mock_post.side_effect = requests.exceptions.Timeout()

        with pytest.raises(Exception, match="Ollama request timed out"):
            client._call_ollama("test prompt", config)

    @patch('src.ollama_client.requests.post')
    def test_call_ollama_request_exception(self, mock_post):
        """Test handling of general request exception."""
        client = OllamaClient()
        config = Config()

        mock_post.side_effect = requests.exceptions.RequestException("API Error")

        with pytest.raises(Exception, match="Ollama API error"):
            client._call_ollama("test prompt", config)

    def test_build_prompt_default(self):
        """Test building prompt with default config."""
        client = OllamaClient()
        config = Config()

        prompt = client._build_prompt("Test PRD content", config)

        assert "Test PRD content" in prompt
        assert "user story format" in prompt.lower()
        assert "JSON" in prompt

    def test_build_prompt_custom(self):
        """Test building prompt with custom prompt."""
        client = OllamaClient()
        config = Config(custom_prompt="Custom: {prd_content}")

        prompt = client._build_prompt("Test PRD", config)

        assert prompt == "Custom: Test PRD"

    def test_build_prompt_with_acceptance_criteria(self):
        """Test building prompt with acceptance criteria enabled."""
        client = OllamaClient()
        config = Config(include_acceptance_criteria=True)

        prompt = client._build_prompt("Test PRD", config)

        assert "acceptance criteria" in prompt.lower()

    def test_build_prompt_without_acceptance_criteria(self):
        """Test building prompt without acceptance criteria."""
        client = OllamaClient()
        config = Config(include_acceptance_criteria=False)

        prompt = client._build_prompt("Test PRD", config)

        # Should not have acceptance criteria instruction
        assert "acceptance criteria as a list" not in prompt.lower()

    def test_build_prompt_with_story_points(self):
        """Test building prompt with story points enabled."""
        client = OllamaClient()
        config = Config(include_story_points=True)

        prompt = client._build_prompt("Test PRD", config)

        assert "story points" in prompt.lower()

    def test_parse_response_valid_json(self):
        """Test parsing valid JSON response."""
        client = OllamaClient()
        response = '{"project_name": "Test", "epics": []}'

        result = client._parse_response(response)

        assert result["project_name"] == "Test"
        assert result["epics"] == []

    def test_parse_response_with_markdown(self):
        """Test parsing response with markdown code blocks."""
        client = OllamaClient()
        response = '```json\n{"project_name": "Test", "epics": []}\n```'

        result = client._parse_response(response)

        assert result["project_name"] == "Test"

    def test_parse_response_with_text_around_json(self):
        """Test parsing response with text around JSON."""
        client = OllamaClient()
        response = 'Here is the result:\n{"project_name": "Test", "epics": []}\nDone.'

        result = client._parse_response(response)

        assert result["project_name"] == "Test"

    def test_parse_response_invalid_json(self):
        """Test parsing invalid JSON response."""
        client = OllamaClient()
        response = "This is not JSON"

        with pytest.raises(ValueError, match="Could not parse valid JSON"):
            client._parse_response(response)

    @patch('src.ollama_client.requests.get')
    def test_test_connection_success(self, mock_get):
        """Test successful connection test."""
        client = OllamaClient()

        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_get.return_value = mock_response

        result = client.test_connection()

        assert result is True
        mock_get.assert_called_once_with("http://localhost:11434/api/tags", timeout=5)

    @patch('src.ollama_client.requests.get')
    def test_test_connection_failure(self, mock_get):
        """Test failed connection test."""
        client = OllamaClient()

        mock_get.side_effect = Exception("Connection failed")

        result = client.test_connection()

        assert result is False

    @patch('src.ollama_client.requests.get')
    def test_list_models_success(self, mock_get):
        """Test successful model listing."""
        client = OllamaClient()

        mock_response = MagicMock()
        mock_response.json.return_value = {
            "models": [
                {"name": "model1"},
                {"name": "model2"}
            ]
        }
        mock_response.raise_for_status = MagicMock()
        mock_get.return_value = mock_response

        result = client.list_models()

        assert result == ["model1", "model2"]

    @patch('src.ollama_client.requests.get')
    def test_list_models_failure(self, mock_get):
        """Test failed model listing."""
        client = OllamaClient()

        mock_get.side_effect = Exception("Failed")

        result = client.list_models()

        assert result == []

    @patch('src.ollama_client.requests.post')
    def test_call_ollama_with_config_params(self, mock_post):
        """Test that Ollama is called with correct config parameters."""
        client = OllamaClient(model="test-model")
        config = Config(temperature=0.5, max_tokens=2048)

        mock_response = MagicMock()
        mock_response.json.return_value = {"response": "test"}
        mock_post.return_value = mock_response

        client._call_ollama("test prompt", config)

        # Verify the payload
        call_args = mock_post.call_args
        payload = call_args[1]['json']

        assert payload['model'] == "test-model"
        assert payload['prompt'] == "test prompt"
        assert payload['stream'] is False
        assert payload['options']['temperature'] == 0.5
        assert payload['options']['num_predict'] == 2048

    @patch('src.ollama_client.requests.post')
    def test_generate_jira_structure_parse_error(self, mock_post):
        """Test error handling when parsing fails."""
        client = OllamaClient()
        config = Config()

        mock_response = MagicMock()
        mock_response.json.return_value = {'response': 'Invalid JSON response'}
        mock_post.return_value = mock_response

        with pytest.raises(Exception, match="Failed to generate JIRA structure"):
            client.generate_jira_structure("Test PRD", config)
