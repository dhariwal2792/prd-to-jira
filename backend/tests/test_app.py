"""Unit tests for app.py."""

import json
import tempfile
from pathlib import Path
import pytest
from unittest.mock import patch, Mock, MagicMock
from io import BytesIO


@pytest.fixture
def app():
    """Create Flask app for testing."""
    import app as app_module
    app_module.app.config['TESTING'] = True
    return app_module.app


@pytest.fixture
def client(app):
    """Create test client."""
    return app.test_client()


class TestHealthEndpoint:
    """Tests for health check endpoint."""

    def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get('/health')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'healthy'
        assert 'timestamp' in data
        assert data['version'] == '1.0'


class TestCheckOllamaEndpoint:
    """Tests for Ollama check endpoint."""

    @patch('app.OllamaClient')
    @patch('app.Config')
    def test_check_ollama_connected(self, mock_config, mock_ollama, client):
        """Test Ollama check when connected."""
        mock_config_instance = Mock()
        mock_config_instance.ollama_host = "http://localhost:11434"
        mock_config_instance.ollama_model = "qwen3:8b"
        mock_config.return_value = mock_config_instance

        mock_client = Mock()
        mock_client.test_connection.return_value = True
        mock_client.list_models.return_value = ["model1", "model2"]
        mock_ollama.return_value = mock_client

        response = client.get('/api/check-ollama')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'connected'
        assert data['host'] == "http://localhost:11434"
        assert data['default_model'] == "qwen3:8b"
        assert len(data['available_models']) == 2

    @patch('app.OllamaClient')
    @patch('app.Config')
    def test_check_ollama_disconnected(self, mock_config, mock_ollama, client):
        """Test Ollama check when disconnected."""
        mock_config_instance = Mock()
        mock_config_instance.ollama_host = "http://localhost:11434"
        mock_config_instance.ollama_model = "qwen3:8b"
        mock_config.return_value = mock_config_instance

        mock_client = Mock()
        mock_client.test_connection.return_value = False
        mock_ollama.return_value = mock_client

        response = client.get('/api/check-ollama')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'disconnected'

    @patch('app.Config')
    def test_check_ollama_error(self, mock_config, client):
        """Test Ollama check with error."""
        mock_config.side_effect = Exception("Config error")

        response = client.get('/api/check-ollama')

        assert response.status_code == 500
        data = json.loads(response.data)
        assert data['status'] == 'error'


class TestConvertEndpoint:
    """Tests for convert PRD endpoint."""

    def test_convert_no_file(self, client):
        """Test convert without file."""
        response = client.post('/api/convert')

        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['error'] == 'No file provided'

    def test_convert_empty_filename(self, client):
        """Test convert with empty filename."""
        data = {'file': (BytesIO(b''), '')}
        response = client.post('/api/convert', data=data)

        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['error'] == 'No file selected'

    def test_convert_invalid_file_type(self, client):
        """Test convert with invalid file type."""
        data = {'file': (BytesIO(b'content'), 'test.xyz')}
        response = client.post('/api/convert', data=data)

        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['error'] == 'Invalid file type'

    @patch('app.session_manager')
    @patch('app.JiraFormatter')
    @patch('app.LLMClient')
    @patch('app.PRDParser')
    def test_convert_success(self, mock_parser, mock_llm, mock_formatter, mock_session, client):
        """Test successful PRD conversion."""
        # Mock parser
        mock_parser_instance = Mock()
        mock_parser_instance.parse.return_value = "PRD content"
        mock_parser.return_value = mock_parser_instance

        # Mock LLM client
        mock_llm_instance = Mock()
        mock_llm_instance.generate_jira_structure.return_value = {
            "project_name": "Test",
            "epics": []
        }
        mock_llm.return_value = mock_llm_instance

        # Mock formatter
        mock_formatter_instance = Mock()
        mock_formatter_instance.format.return_value = {
            "project_name": "Test",
            "epics": [],
            "metadata": {}
        }
        mock_formatter.return_value = mock_formatter_instance

        # Mock session manager
        mock_session.create_session.return_value = "test-session-id"

        data = {'file': (BytesIO(b'PRD content'), 'test.txt')}
        response = client.post('/api/convert', data=data)

        assert response.status_code == 200
        result = json.loads(response.data)
        assert result['success'] is True
        assert result['session_id'] == "test-session-id"


class TestConvertCsvEndpoint:
    """Tests for convert PRD to CSV endpoint."""

    def test_convert_csv_no_file(self, client):
        """Test CSV convert without file."""
        response = client.post('/api/convert-csv')

        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['error'] == 'No file provided'

    @patch('app.session_manager')
    @patch('app.JiraFormatter')
    @patch('app.LLMClient')
    @patch('app.PRDParser')
    @patch('app.send_file')
    def test_convert_csv_success(self, mock_send, mock_parser, mock_llm, mock_formatter, mock_session, client):
        """Test successful CSV conversion."""
        from flask import Response

        # Mock parser
        mock_parser_instance = Mock()
        mock_parser_instance.parse.return_value = "PRD content"
        mock_parser.return_value = mock_parser_instance

        # Mock LLM client
        mock_llm_instance = Mock()
        mock_llm_instance.generate_jira_structure.return_value = {
            "project_name": "Test",
            "epics": []
        }
        mock_llm.return_value = mock_llm_instance

        # Mock formatter
        mock_formatter_instance = Mock()
        mock_formatter_instance.format.return_value = {
            "project_name": "Test",
            "epics": [],
            "metadata": {}
        }
        mock_formatter.return_value = mock_formatter_instance

        # Mock send_file to return a proper response
        mock_response = Response("csv_content", mimetype='text/csv')
        mock_send.return_value = mock_response

        data = {'file': (BytesIO(b'PRD content'), 'test.txt')}
        response = client.post('/api/convert-csv', data=data)

        # send_file is called, so check formatter methods were called
        mock_formatter_instance.export_to_csv.assert_called_once()


class TestEnhanceStoryEndpoint:
    """Tests for enhance story endpoint."""

    def test_enhance_story_no_data(self, client):
        """Test enhance story without data."""
        response = client.post('/api/story/enhance', data=json.dumps(None), content_type='application/json')

        # May return 400 or 500 depending on how Flask handles null JSON
        assert response.status_code in [400, 500]

    def test_enhance_story_missing_fields(self, client):
        """Test enhance story with missing required fields."""
        data = {
            "session_id": "test-id",
            "epic_index": 0
            # Missing story_index and action
        }
        response = client.post(
            '/api/story/enhance',
            data=json.dumps(data),
            content_type='application/json'
        )

        assert response.status_code == 400

    @patch('app.session_manager')
    def test_enhance_story_session_not_found(self, mock_session, client):
        """Test enhance story with non-existent session."""
        mock_session.get_jira_data.return_value = None

        data = {
            "session_id": "nonexistent",
            "epic_index": 0,
            "story_index": 0,
            "action": "refine"
        }
        response = client.post(
            '/api/story/enhance',
            data=json.dumps(data),
            content_type='application/json'
        )

        assert response.status_code == 404

    def test_enhance_story_invalid_action(self, client):
        """Test enhance story with invalid action."""
        with patch('app.session_manager') as mock_session:
            mock_session.get_jira_data.return_value = {
                "epics": [{"stories": [{"title": "Story"}]}]
            }

            data = {
                "session_id": "test-id",
                "epic_index": 0,
                "story_index": 0,
                "action": "invalid_action"
            }
            response = client.post(
                '/api/story/enhance',
                data=json.dumps(data),
                content_type='application/json'
            )

            assert response.status_code == 400


class TestSessionEndpoints:
    """Tests for session management endpoints."""

    @patch('app.session_manager')
    def test_list_sessions(self, mock_session, client):
        """Test listing sessions."""
        mock_session.list_sessions.return_value = [
            {
                "session_id": "id1",
                "project_name": "Project 1",
                "epic_count": 2,
                "story_count": 5
            }
        ]

        response = client.get('/api/sessions')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        assert len(data['sessions']) == 1

    @patch('app.session_manager')
    def test_get_session_existing(self, mock_session, client):
        """Test getting existing session."""
        mock_session.get_session.return_value = {
            "session_id": "test-id",
            "jira_data": {}
        }

        response = client.get('/api/sessions/test-id')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True

    @patch('app.session_manager')
    def test_get_session_not_found(self, mock_session, client):
        """Test getting non-existent session."""
        mock_session.get_session.return_value = None

        response = client.get('/api/sessions/nonexistent')

        assert response.status_code == 404

    @patch('app.session_manager')
    def test_delete_session_existing(self, mock_session, client):
        """Test deleting existing session."""
        mock_session.delete_session.return_value = True

        response = client.delete('/api/sessions/test-id')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True

    @patch('app.session_manager')
    def test_delete_session_not_found(self, mock_session, client):
        """Test deleting non-existent session."""
        mock_session.delete_session.return_value = False

        response = client.delete('/api/sessions/nonexistent')

        assert response.status_code == 404


class TestIndexEndpoint:
    """Tests for index/documentation endpoint."""

    def test_index(self, client):
        """Test index endpoint."""
        response = client.get('/')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['name'] == 'PRD to JIRA Converter API with LangGraph Memory'
        assert 'endpoints' in data
        assert 'documentation' in data


class TestErrorHandlers:
    """Tests for error handlers."""

    def test_404_handler(self, client):
        """Test 404 error handler."""
        response = client.get('/nonexistent-endpoint')

        assert response.status_code == 404
        data = json.loads(response.data)
        assert data['error'] == 'Not found'


class TestAllowedFile:
    """Tests for allowed_file function."""

    def test_allowed_file_valid(self):
        """Test allowed_file with valid extensions."""
        from app import allowed_file

        assert allowed_file('test.txt') is True
        assert allowed_file('test.md') is True
        assert allowed_file('test.markdown') is True
        assert allowed_file('test.pdf') is True
        assert allowed_file('test.docx') is True

    def test_allowed_file_invalid(self):
        """Test allowed_file with invalid extensions."""
        from app import allowed_file

        assert allowed_file('test.xyz') is False
        assert allowed_file('test') is False
        assert allowed_file('test.exe') is False

    def test_allowed_file_no_extension(self):
        """Test allowed_file with no extension."""
        from app import allowed_file

        assert allowed_file('test') is False
