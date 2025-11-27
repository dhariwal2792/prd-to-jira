"""Unit tests for src/session_manager.py."""

import pytest
from unittest.mock import patch, Mock
from src.session_manager import SessionManager
from datetime import datetime


class TestSessionManager:
    """Test cases for SessionManager class."""

    def test_init(self):
        """Test SessionManager initialization."""
        manager = SessionManager()

        assert isinstance(manager.sessions, dict)
        assert isinstance(manager._agents, dict)
        assert len(manager.sessions) == 0
        assert len(manager._agents) == 0

    @patch('src.story_agent.StoryEnhancementAgent')
    @patch('src.config.Config')
    def test_create_session_with_ollama(self, mock_config_class, mock_agent_class):
        """Test creating session with Ollama provider."""
        manager = SessionManager()

        mock_config = Mock()
        mock_config.llm_provider = "ollama"
        mock_config.ollama_model = "test-model"
        mock_config.temperature = 0.7
        mock_config.ollama_host = "http://localhost:11434"
        mock_config_class.return_value = mock_config

        mock_agent = Mock()
        mock_agent_class.return_value = mock_agent

        jira_data = {
            "project_name": "Test",
            "metadata": {"epic_count": 1, "story_count": 2}
        }

        session_id = manager.create_session(jira_data)

        assert session_id is not None
        assert session_id in manager.sessions
        assert session_id in manager._agents
        assert manager.sessions[session_id]["jira_data"] == jira_data
        assert manager.sessions[session_id]["conversation_count"] == 0

        # Verify agent was created with correct params
        mock_agent_class.assert_called_once_with(
            provider="ollama",
            model="test-model",
            temperature=0.7,
            base_url="http://localhost:11434"
        )

    @patch.dict('os.environ', {'GOOGLE_API_KEY': 'test_key'})
    @patch('src.story_agent.StoryEnhancementAgent')
    @patch('src.config.Config')
    def test_create_session_with_gemini(self, mock_config_class, mock_agent_class):
        """Test creating session with Gemini provider."""
        manager = SessionManager()

        mock_config = Mock()
        mock_config.llm_provider = "gemini"
        mock_config.gemini_model = "gemini-pro"
        mock_config.temperature = 0.5
        mock_config_class.return_value = mock_config

        mock_agent = Mock()
        mock_agent_class.return_value = mock_agent

        jira_data = {"project_name": "Test"}

        session_id = manager.create_session(jira_data)

        assert session_id in manager.sessions

        # Verify agent was created with correct params
        mock_agent_class.assert_called_once_with(
            provider="gemini",
            model="gemini-pro",
            temperature=0.5
        )

    def test_get_session_existing(self):
        """Test getting existing session."""
        manager = SessionManager()
        manager.sessions["test-id"] = {
            "session_id": "test-id",
            "jira_data": {},
            "created_at": "2024-01-01T00:00:00Z",
            "last_accessed": "2024-01-01T00:00:00Z",
            "conversation_count": 0
        }

        session = manager.get_session("test-id")

        assert session is not None
        assert session["session_id"] == "test-id"
        # last_accessed should be updated
        assert session["last_accessed"] != "2024-01-01T00:00:00Z"

    def test_get_session_nonexistent(self):
        """Test getting non-existent session."""
        manager = SessionManager()

        session = manager.get_session("nonexistent-id")

        assert session is None

    def test_get_jira_data_existing(self):
        """Test getting JIRA data from existing session."""
        manager = SessionManager()
        jira_data = {"project_name": "Test"}
        manager.sessions["test-id"] = {
            "jira_data": jira_data,
            "last_accessed": "2024-01-01T00:00:00Z"
        }

        result = manager.get_jira_data("test-id")

        assert result == jira_data

    def test_get_jira_data_nonexistent(self):
        """Test getting JIRA data from non-existent session."""
        manager = SessionManager()

        result = manager.get_jira_data("nonexistent-id")

        assert result is None

    def test_update_conversation_count(self):
        """Test updating conversation count."""
        manager = SessionManager()
        manager.sessions["test-id"] = {
            "conversation_count": 5
        }

        manager.update_conversation_count("test-id")

        assert manager.sessions["test-id"]["conversation_count"] == 6

    def test_update_conversation_count_nonexistent(self):
        """Test updating conversation count for non-existent session."""
        manager = SessionManager()

        # Should not raise error
        manager.update_conversation_count("nonexistent-id")

    def test_list_sessions(self):
        """Test listing all sessions."""
        manager = SessionManager()
        manager.sessions["id1"] = {
            "jira_data": {
                "project_name": "Project 1",
                "metadata": {"epic_count": 2, "story_count": 5}
            },
            "created_at": "2024-01-01T00:00:00Z",
            "last_accessed": "2024-01-01T01:00:00Z",
            "conversation_count": 3
        }
        manager.sessions["id2"] = {
            "jira_data": {
                "project_name": "Project 2",
                "metadata": {"epic_count": 1, "story_count": 3}
            },
            "created_at": "2024-01-02T00:00:00Z",
            "last_accessed": "2024-01-02T01:00:00Z",
            "conversation_count": 1
        }

        sessions = manager.list_sessions()

        assert len(sessions) == 2
        assert sessions[0]["session_id"] == "id1"
        assert sessions[0]["project_name"] == "Project 1"
        assert sessions[0]["epic_count"] == 2
        assert sessions[0]["story_count"] == 5
        assert sessions[0]["conversation_count"] == 3

    def test_get_agent_existing(self):
        """Test getting existing agent."""
        manager = SessionManager()
        mock_agent = Mock()
        manager._agents["test-id"] = mock_agent

        agent = manager.get_agent("test-id")

        assert agent == mock_agent

    def test_get_agent_nonexistent(self):
        """Test getting non-existent agent."""
        manager = SessionManager()

        agent = manager.get_agent("nonexistent-id")

        assert agent is None

    def test_delete_session_existing(self):
        """Test deleting existing session."""
        manager = SessionManager()
        manager.sessions["test-id"] = {"data": "test"}
        manager._agents["test-id"] = Mock()

        result = manager.delete_session("test-id")

        assert result is True
        assert "test-id" not in manager.sessions
        assert "test-id" not in manager._agents

    def test_delete_session_nonexistent(self):
        """Test deleting non-existent session."""
        manager = SessionManager()

        result = manager.delete_session("nonexistent-id")

        assert result is False

    def test_session_exists_true(self):
        """Test checking if session exists (true case)."""
        manager = SessionManager()
        manager.sessions["test-id"] = {}

        result = manager.session_exists("test-id")

        assert result is True

    def test_session_exists_false(self):
        """Test checking if session exists (false case)."""
        manager = SessionManager()

        result = manager.session_exists("nonexistent-id")

        assert result is False

    def test_update_story_success(self):
        """Test successfully updating a story."""
        manager = SessionManager()
        manager.sessions["test-id"] = {
            "jira_data": {
                "epics": [
                    {
                        "stories": [
                            {"title": "Story 1"},
                            {"title": "Story 2"}
                        ]
                    }
                ]
            },
            "last_accessed": "2024-01-01T00:00:00Z"
        }

        updated_story = {"title": "Updated Story 2", "description": "New desc"}
        result = manager.update_story("test-id", 0, 1, updated_story)

        assert result is True
        assert manager.sessions["test-id"]["jira_data"]["epics"][0]["stories"][1] == updated_story
        # last_accessed should be updated
        assert manager.sessions["test-id"]["last_accessed"] != "2024-01-01T00:00:00Z"

    def test_update_story_invalid_session(self):
        """Test updating story with invalid session."""
        manager = SessionManager()

        result = manager.update_story("nonexistent-id", 0, 0, {})

        assert result is False

    def test_update_story_invalid_epic_index(self):
        """Test updating story with invalid epic index."""
        manager = SessionManager()
        manager.sessions["test-id"] = {
            "jira_data": {
                "epics": [
                    {"stories": [{"title": "Story"}]}
                ]
            }
        }

        result = manager.update_story("test-id", 5, 0, {})

        assert result is False

    def test_update_story_invalid_story_index(self):
        """Test updating story with invalid story index."""
        manager = SessionManager()
        manager.sessions["test-id"] = {
            "jira_data": {
                "epics": [
                    {"stories": [{"title": "Story"}]}
                ]
            }
        }

        result = manager.update_story("test-id", 0, 5, {})

        assert result is False

    def test_update_story_negative_indices(self):
        """Test updating story with negative indices."""
        manager = SessionManager()
        manager.sessions["test-id"] = {
            "jira_data": {
                "epics": [
                    {"stories": [{"title": "Story"}]}
                ]
            }
        }

        result = manager.update_story("test-id", -1, 0, {})

        assert result is False

    @patch('src.story_agent.StoryEnhancementAgent')
    @patch('src.config.Config')
    def test_create_session_generates_unique_ids(self, mock_config_class, mock_agent_class):
        """Test that create_session generates unique session IDs."""
        manager = SessionManager()

        mock_config = Mock()
        mock_config.llm_provider = "ollama"
        mock_config.ollama_model = "test"
        mock_config.temperature = 0.7
        mock_config.ollama_host = "http://localhost:11434"
        mock_config_class.return_value = mock_config

        mock_agent = Mock()
        mock_agent_class.return_value = mock_agent

        jira_data = {"project_name": "Test"}

        session_id_1 = manager.create_session(jira_data)
        session_id_2 = manager.create_session(jira_data)

        assert session_id_1 != session_id_2
