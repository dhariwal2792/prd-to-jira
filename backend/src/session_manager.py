"""Session manager for storing JIRA data and conversation history."""

import uuid
from typing import Dict, Any, Optional
from datetime import datetime


class SessionManager:
    """Manages sessions for JIRA data and conversation history."""

    def __init__(self):
        """Initialize session manager with in-memory storage."""
        self.sessions: Dict[str, Dict[str, Any]] = {}
        self._agents: Dict[str, Any] = {}  # Store agent instances separately

    def create_session(self, jira_data: Dict[str, Any]) -> str:
        """Create a new session and store JIRA data.

        Args:
            jira_data: Complete JIRA output from PRD conversion

        Returns:
            session_id: Unique session identifier
        """
        session_id = str(uuid.uuid4())

        # Create a StoryEnhancementAgent instance for this session
        from src.story_agent import StoryEnhancementAgent
        from src.config import Config

        config = Config()

        # Determine provider-specific arguments
        if config.llm_provider == "ollama":
            agent = StoryEnhancementAgent(
                provider="ollama",
                model=config.ollama_model,
                temperature=config.temperature,
                base_url=config.ollama_host
            )
        elif config.llm_provider == "gemini":
            agent = StoryEnhancementAgent(
                provider="gemini",
                model=config.gemini_model,
                temperature=config.temperature
            )
        else:
            # Default to Ollama
            agent = StoryEnhancementAgent(
                provider="ollama",
                model=config.ollama_model,
                temperature=config.temperature,
                base_url=config.ollama_host
            )

        # Store agent separately (not JSON serializable)
        self._agents[session_id] = agent

        self.sessions[session_id] = {
            "session_id": session_id,
            "jira_data": jira_data,
            "created_at": datetime.utcnow().isoformat() + "Z",
            "last_accessed": datetime.utcnow().isoformat() + "Z",
            "conversation_count": 0
        }

        return session_id

    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve session data.

        Args:
            session_id: Session identifier

        Returns:
            Session data or None if not found
        """
        session = self.sessions.get(session_id)
        if session:
            # Update last accessed time
            session["last_accessed"] = datetime.utcnow().isoformat() + "Z"
        return session

    def update_conversation_count(self, session_id: str):
        """Increment conversation count for a session.

        Args:
            session_id: Session identifier
        """
        session = self.sessions.get(session_id)
        if session:
            session["conversation_count"] += 1

    def get_jira_data(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get JIRA data from session.

        Args:
            session_id: Session identifier

        Returns:
            JIRA data or None if session not found
        """
        session = self.get_session(session_id)
        return session["jira_data"] if session else None

    def list_sessions(self) -> list:
        """List all active sessions.

        Returns:
            List of session summaries
        """
        return [
            {
                "session_id": sid,
                "project_name": data["jira_data"].get("project_name", "Unknown"),
                "epic_count": data["jira_data"]["metadata"]["epic_count"],
                "story_count": data["jira_data"]["metadata"]["story_count"],
                "created_at": data["created_at"],
                "last_accessed": data["last_accessed"],
                "conversation_count": data["conversation_count"]
            }
            for sid, data in self.sessions.items()
        ]

    def get_agent(self, session_id: str) -> Optional[Any]:
        """Get the StoryEnhancementAgent for a session.

        Args:
            session_id: Session identifier

        Returns:
            StoryEnhancementAgent instance or None if not found
        """
        return self._agents.get(session_id)

    def delete_session(self, session_id: str) -> bool:
        """Delete a session.

        Args:
            session_id: Session identifier

        Returns:
            True if deleted, False if not found
        """
        if session_id in self.sessions:
            del self.sessions[session_id]
            # Also delete the agent instance
            if session_id in self._agents:
                del self._agents[session_id]
            return True
        return False

    def session_exists(self, session_id: str) -> bool:
        """Check if session exists.

        Args:
            session_id: Session identifier

        Returns:
            True if session exists
        """
        return session_id in self.sessions

    def update_story(
        self,
        session_id: str,
        epic_index: int,
        story_index: int,
        updated_story: Dict[str, Any]
    ) -> bool:
        """Update a specific story in the session's JIRA data.

        Args:
            session_id: Session identifier
            epic_index: Index of the epic containing the story
            story_index: Index of the story within the epic
            updated_story: Updated story data

        Returns:
            True if updated successfully, False otherwise
        """
        session = self.sessions.get(session_id)
        if not session:
            return False

        jira_data = session.get("jira_data")
        if not jira_data:
            return False

        epics = jira_data.get("epics", [])
        if epic_index < 0 or epic_index >= len(epics):
            return False

        stories = epics[epic_index].get("stories", [])
        if story_index < 0 or story_index >= len(stories):
            return False

        # Update the story
        stories[story_index] = updated_story

        # Update last accessed time
        session["last_accessed"] = datetime.utcnow().isoformat() + "Z"

        return True


# Global session manager instance
session_manager = SessionManager()
