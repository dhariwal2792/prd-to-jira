"""Extended unit tests for app.py to increase coverage."""

import json
import tempfile
from pathlib import Path
import pytest
from unittest.mock import patch, Mock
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


class TestConvertEndpointExtended:
    """Extended tests for convert endpoint."""

    @patch('app.session_manager')
    @patch('app.JiraFormatter')
    @patch('app.LLMClient')
    @patch('app.PRDParser')
    def test_convert_with_custom_params(self, mock_parser, mock_llm, mock_formatter, mock_session, client):
        """Test convert with custom parameters."""
        mock_parser_instance = Mock()
        mock_parser_instance.parse.return_value = "PRD content"
        mock_parser.return_value = mock_parser_instance

        mock_llm_instance = Mock()
        mock_llm_instance.generate_jira_structure.return_value = {
            "project_name": "Test",
            "epics": []
        }
        mock_llm.return_value = mock_llm_instance

        mock_formatter_instance = Mock()
        mock_formatter_instance.format.return_value = {
            "project_name": "Test",
            "epics": [],
            "metadata": {}
        }
        mock_formatter.return_value = mock_formatter_instance

        mock_session.create_session.return_value = "test-session-id"

        data = {
            'file': (BytesIO(b'PRD content'), 'test.txt'),
            'model': 'custom-model',
            'include_acceptance_criteria': 'true',
            'include_story_points': 'false',
            'temperature': '0.5'
        }
        response = client.post('/api/convert', data=data)

        assert response.status_code == 200

    @patch('app.PRDParser')
    def test_convert_file_not_found_error(self, mock_parser, client):
        """Test convert with file not found error."""
        mock_parser_instance = Mock()
        mock_parser_instance.parse.side_effect = FileNotFoundError("File not found")
        mock_parser.return_value = mock_parser_instance

        data = {'file': (BytesIO(b'content'), 'test.txt')}
        response = client.post('/api/convert', data=data)

        assert response.status_code == 404

    @patch('app.PRDParser')
    def test_convert_value_error(self, mock_parser, client):
        """Test convert with value error."""
        mock_parser_instance = Mock()
        mock_parser_instance.parse.side_effect = ValueError("Invalid value")
        mock_parser.return_value = mock_parser_instance

        data = {'file': (BytesIO(b'content'), 'test.txt')}
        response = client.post('/api/convert', data=data)

        assert response.status_code == 400


class TestAcceptEnhancementEndpoint:
    """Tests for accept enhancement endpoint."""

    def test_accept_enhancement_no_data(self, client):
        """Test accept enhancement without data."""
        response = client.post('/api/story/accept', content_type='application/json')

        assert response.status_code in [400, 500]

    def test_accept_enhancement_missing_fields(self, client):
        """Test accept enhancement with missing fields."""
        data = {
            "session_id": "test-id",
            "epic_index": 0
        }
        response = client.post(
            '/api/story/accept',
            data=json.dumps(data),
            content_type='application/json'
        )

        assert response.status_code == 400

    @patch('app.session_manager')
    def test_accept_enhancement_session_not_found(self, mock_session, client):
        """Test accept enhancement with non-existent session."""
        mock_session.get_jira_data.return_value = None

        data = {
            "session_id": "nonexistent",
            "epic_index": 0,
            "story_index": 0,
            "current_story": {"title": "Story"}
        }
        response = client.post(
            '/api/story/accept',
            data=json.dumps(data),
            content_type='application/json'
        )

        assert response.status_code == 404

    @patch('app.session_manager')
    def test_accept_enhancement_invalid_indices(self, mock_session, client):
        """Test accept enhancement with invalid indices."""
        mock_session.get_jira_data.return_value = {
            "epics": [{"stories": [{"title": "Story"}]}]
        }

        data = {
            "session_id": "test-id",
            "epic_index": 99,
            "story_index": 0,
            "current_story": {"title": "Updated"}
        }
        response = client.post(
            '/api/story/accept',
            data=json.dumps(data),
            content_type='application/json'
        )

        assert response.status_code == 400

    @patch('app.session_manager')
    def test_accept_enhancement_update_failure(self, mock_session, client):
        """Test accept enhancement when update fails."""
        mock_session.get_jira_data.return_value = {
            "epics": [{"stories": [{"title": "Story"}]}]
        }
        mock_session.update_story.return_value = False

        data = {
            "session_id": "test-id",
            "epic_index": 0,
            "story_index": 0,
            "current_story": {"title": "Updated"}
        }
        response = client.post(
            '/api/story/accept',
            data=json.dumps(data),
            content_type='application/json'
        )

        assert response.status_code == 500

    @patch('app.session_manager')
    def test_accept_enhancement_success(self, mock_session, client):
        """Test successful accept enhancement."""
        mock_session.get_jira_data.return_value = {
            "epics": [{"stories": [{"title": "Story"}]}]
        }
        mock_session.update_story.return_value = True

        data = {
            "session_id": "test-id",
            "epic_index": 0,
            "story_index": 0,
            "current_story": {"title": "Updated Story"}
        }
        response = client.post(
            '/api/story/accept',
            data=json.dumps(data),
            content_type='application/json'
        )

        assert response.status_code == 200
        result = json.loads(response.data)
        assert result['success'] is True


class TestEnhanceStoryEndpointExtended:
    """Extended tests for enhance story endpoint."""

    @patch('app.session_manager')
    def test_enhance_story_invalid_epic_index(self, mock_session, client):
        """Test enhance story with invalid epic index."""
        mock_session.get_jira_data.return_value = {
            "epics": [{"stories": [{"title": "Story"}]}]
        }

        data = {
            "session_id": "test-id",
            "epic_index": 99,
            "story_index": 0,
            "action": "refine"
        }
        response = client.post(
            '/api/story/enhance',
            data=json.dumps(data),
            content_type='application/json'
        )

        assert response.status_code == 400

    @patch('app.session_manager')
    def test_enhance_story_invalid_story_index(self, mock_session, client):
        """Test enhance story with invalid story index."""
        mock_session.get_jira_data.return_value = {
            "epics": [{"stories": [{"title": "Story"}]}]
        }

        data = {
            "session_id": "test-id",
            "epic_index": 0,
            "story_index": 99,
            "action": "refine"
        }
        response = client.post(
            '/api/story/enhance',
            data=json.dumps(data),
            content_type='application/json'
        )

        assert response.status_code == 400

    @patch('app.session_manager')
    def test_enhance_story_agent_not_found(self, mock_session, client):
        """Test enhance story when agent not found."""
        mock_session.get_jira_data.return_value = {
            "epics": [{"stories": [{"title": "Story"}]}],
            "prd_content": "PRD"
        }
        mock_session.get_agent.return_value = None

        data = {
            "session_id": "test-id",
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

    @patch('app.session_manager')
    def test_enhance_story_success_with_message(self, mock_session, client):
        """Test successful story enhancement with user message."""
        mock_session.get_jira_data.return_value = {
            "epics": [{"stories": [{"title": "Story"}]}],
            "prd_content": "PRD"
        }
        mock_agent = Mock()
        mock_agent.enhance_story.return_value = {
            "enhancement": {"changes": "Updated"},
            "current_story": {"title": "Enhanced Story"},
            "previous_story": {"title": "Story"}
        }
        mock_session.get_agent.return_value = mock_agent

        data = {
            "session_id": "test-id",
            "epic_index": 0,
            "story_index": 0,
            "action": "refine",
            "message": "Make it better"
        }
        response = client.post(
            '/api/story/enhance',
            data=json.dumps(data),
            content_type='application/json'
        )

        assert response.status_code == 200
        result = json.loads(response.data)
        assert result['success'] is True
        assert result['action'] == "refine"
