"""Unit tests for src/story_agent.py."""

import json
import pytest
from unittest.mock import Mock, patch, MagicMock
from src.story_agent import StoryEnhancementAgent, AgentState


class TestStoryEnhancementAgent:
    """Test cases for StoryEnhancementAgent class."""

    @patch('src.story_agent.LLMProvider.create_llm')
    def test_init_with_ollama(self, mock_create_llm):
        """Test initialization with Ollama provider."""
        mock_llm = Mock()
        mock_create_llm.return_value = mock_llm

        agent = StoryEnhancementAgent(
            provider="ollama",
            model="test-model",
            temperature=0.7
        )

        assert agent.provider == "ollama"
        assert agent.model == "test-model"
        assert agent.temperature == 0.7
        assert agent.llm == mock_llm

    @patch.dict('os.environ', {'GOOGLE_API_KEY': 'test_key'})
    @patch('src.story_agent.LLMProvider.create_llm')
    def test_init_with_gemini(self, mock_create_llm):
        """Test initialization with Gemini provider."""
        mock_llm = Mock()
        mock_create_llm.return_value = mock_llm

        agent = StoryEnhancementAgent(
            provider="gemini",
            model="gemini-pro",
            temperature=0.5
        )

        assert agent.provider == "gemini"
        assert agent.model == "gemini-pro"

    @patch('src.story_agent.LLMProvider.create_llm')
    def test_parse_json_response_valid(self, mock_create_llm):
        """Test parsing valid JSON response."""
        agent = StoryEnhancementAgent()

        response = '{"title": "Test", "description": "Description"}'
        result = agent._parse_json_response(response)

        assert result["title"] == "Test"
        assert result["description"] == "Description"

    @patch('src.story_agent.LLMProvider.create_llm')
    def test_parse_json_response_with_markdown(self, mock_create_llm):
        """Test parsing JSON wrapped in markdown."""
        agent = StoryEnhancementAgent()

        response = '```json\n{"title": "Test"}\n```'
        result = agent._parse_json_response(response)

        assert result["title"] == "Test"

    @patch('src.story_agent.LLMProvider.create_llm')
    def test_parse_json_response_with_text(self, mock_create_llm):
        """Test parsing JSON embedded in text."""
        agent = StoryEnhancementAgent()

        response = 'Here is the result: {"title": "Test"} - done'
        result = agent._parse_json_response(response)

        assert result["title"] == "Test"

    @patch('src.story_agent.LLMProvider.create_llm')
    def test_parse_json_response_invalid(self, mock_create_llm):
        """Test parsing invalid JSON response."""
        agent = StoryEnhancementAgent()

        response = 'Not valid JSON at all'
        result = agent._parse_json_response(response)

        assert "error" in result
        assert result["error"] == "Could not parse JSON response"

    @patch('src.story_agent.LLMProvider.create_llm')
    def test_route_action(self, mock_create_llm):
        """Test action routing."""
        agent = StoryEnhancementAgent()

        state = {"action": "refine"}
        result = agent._route_action(state)

        assert result == state

    @patch('src.story_agent.LLMProvider.create_llm')
    def test_determine_next_node(self, mock_create_llm):
        """Test determining next node based on action."""
        agent = StoryEnhancementAgent()

        assert agent._determine_next_node({"action": "refine"}) == "refine"
        assert agent._determine_next_node({"action": "split"}) == "split"
        assert agent._determine_next_node({"action": "dependencies"}) == "dependencies"
        assert agent._determine_next_node({"action": "acceptance_criteria"}) == "acceptance_criteria"

    @patch('src.story_agent.LLMProvider.create_llm')
    def test_refine_story(self, mock_create_llm):
        """Test refining a story."""
        mock_llm = Mock()
        mock_response = Mock()
        mock_response.content = json.dumps({
            "title": "Refined title",
            "description": "Refined description",
            "priority": "High",
            "story_points": 8,
            "acceptance_criteria": ["AC1", "AC2"],
            "changes_made": "Improved clarity"
        })
        mock_llm.invoke.return_value = mock_response
        mock_create_llm.return_value = mock_llm

        agent = StoryEnhancementAgent()

        state = {
            "story": {"title": "Original", "description": "Orig desc"},
            "current_story": {"title": "Original", "description": "Orig desc"},
            "messages": [Mock(content="Make it better")],
            "prd_content": "Original PRD"
        }

        result = agent._refine_story(state)

        assert result["current_story"]["title"] == "Refined title"
        assert result["current_story"]["description"] == "Refined description"
        assert result["result"]["changes_made"] == "Improved clarity"

    @patch('src.story_agent.LLMProvider.create_llm')
    def test_split_story(self, mock_create_llm):
        """Test splitting a story."""
        mock_llm = Mock()
        mock_response = Mock()
        mock_response.content = json.dumps({
            "sub_stories": [
                {
                    "title": "Sub-story 1",
                    "description": "First part",
                    "priority": "High",
                    "story_points": 3,
                    "acceptance_criteria": ["AC1"],
                    "sequence": 1
                },
                {
                    "title": "Sub-story 2",
                    "description": "Second part",
                    "priority": "Medium",
                    "story_points": 2,
                    "acceptance_criteria": ["AC2"],
                    "sequence": 2
                }
            ],
            "split_rationale": "Split for better manageability"
        })
        mock_llm.invoke.return_value = mock_response
        mock_create_llm.return_value = mock_llm

        agent = StoryEnhancementAgent()

        state = {
            "story": {
                "title": "Large story",
                "description": "Too big",
                "story_points": 13,
                "acceptance_criteria": ["AC1", "AC2"]
            }
        }

        result = agent._split_story(state)

        assert len(result["result"]["sub_stories"]) == 2
        assert result["result"]["split_rationale"] == "Split for better manageability"

    @patch('src.story_agent.LLMProvider.create_llm')
    def test_map_dependencies(self, mock_create_llm):
        """Test mapping dependencies."""
        mock_llm = Mock()
        mock_response = Mock()
        mock_response.content = json.dumps({
            "blockers": [
                {"story_title": "Story A", "reason": "Must be done first"}
            ],
            "blocks": [
                {"story_title": "Story C", "reason": "Depends on this"}
            ],
            "parallel_work": ["Story D", "Story E"],
            "recommended_order": 2,
            "dependency_notes": "Clear dependencies identified"
        })
        mock_llm.invoke.return_value = mock_response
        mock_create_llm.return_value = mock_llm

        agent = StoryEnhancementAgent()

        state = {
            "story": {"title": "Story B", "description": "Target story"},
            "current_story": {"title": "Story B", "description": "Target story"},
            "epic_context": {"title": "Epic", "description": "Epic desc"},
            "all_stories": [
                {"title": "Story A", "priority": "High"},
                {"title": "Story B", "priority": "Medium"},
                {"title": "Story C", "priority": "Low"}
            ]
        }

        result = agent._map_dependencies(state)

        assert len(result["result"]["blockers"]) == 1
        assert len(result["result"]["blocks"]) == 1
        assert result["current_story"]["dependencies"]["recommended_order"] == 2

    @patch('src.story_agent.LLMProvider.create_llm')
    def test_enhance_acceptance_criteria(self, mock_create_llm):
        """Test enhancing acceptance criteria."""
        mock_llm = Mock()
        mock_response = Mock()
        mock_response.content = json.dumps({
            "acceptance_criteria": [
                "Given user is logged in, When they click submit, Then form is submitted",
                "Given invalid input, When form is submitted, Then error is shown"
            ],
            "test_scenarios": [
                {
                    "scenario": "Happy path",
                    "steps": ["Step 1", "Step 2"],
                    "expected_result": "Success"
                }
            ],
            "edge_cases": ["Empty input", "Network failure"]
        })
        mock_llm.invoke.return_value = mock_response
        mock_create_llm.return_value = mock_llm

        agent = StoryEnhancementAgent()

        state = {
            "story": {"title": "Story", "description": "Desc"},
            "current_story": {"title": "Story", "description": "Desc", "acceptance_criteria": []},
            "messages": [Mock(content="Make them detailed")]
        }

        result = agent._enhance_acceptance_criteria(state)

        assert len(result["current_story"]["acceptance_criteria"]) == 2
        assert "test_scenarios" in result["current_story"]
        assert "edge_cases" in result["current_story"]

    @patch('src.story_agent.LLMProvider.create_llm')
    def test_enhance_story_first_call(self, mock_create_llm):
        """Test enhance_story on first call (no checkpoint)."""
        mock_llm = Mock()
        mock_response = Mock()
        mock_response.content = json.dumps({
            "title": "Enhanced",
            "description": "Enhanced desc",
            "priority": "High",
            "story_points": 5,
            "acceptance_criteria": ["AC1"],
            "changes_made": "Refined"
        })
        mock_llm.invoke.return_value = mock_response
        mock_create_llm.return_value = mock_llm

        agent = StoryEnhancementAgent()

        story = {"title": "Original", "description": "Original desc"}

        result = agent.enhance_story(
            story=story,
            action="refine",
            session_id="test-session",
            user_message="Improve it"
        )

        assert "enhancement" in result
        assert "current_story" in result
        assert "previous_story" in result
        assert result["previous_story"] == story

    @patch('src.story_agent.LLMProvider.create_llm')
    def test_enhance_story_with_epic_context(self, mock_create_llm):
        """Test enhance_story with epic context."""
        mock_llm = Mock()
        mock_response = Mock()
        mock_response.content = json.dumps({
            "blockers": [],
            "blocks": [],
            "parallel_work": [],
            "recommended_order": 1,
            "dependency_notes": "No dependencies"
        })
        mock_llm.invoke.return_value = mock_response
        mock_create_llm.return_value = mock_llm

        agent = StoryEnhancementAgent()

        story = {"title": "Story", "description": "Desc"}
        epic_context = {"title": "Epic", "description": "Epic desc"}
        all_stories = [story]

        result = agent.enhance_story(
            story=story,
            action="dependencies",
            session_id="test-session",
            epic_context=epic_context,
            all_stories=all_stories
        )

        assert "enhancement" in result
        assert "current_story" in result

    @patch('src.story_agent.LLMProvider.create_llm')
    def test_build_graph(self, mock_create_llm):
        """Test that graph is built correctly."""
        agent = StoryEnhancementAgent()

        assert agent.graph is not None
        assert agent.memory is not None

    @patch('src.story_agent.LLMProvider.create_llm')
    def test_refine_story_without_messages(self, mock_create_llm):
        """Test refining story without user messages."""
        mock_llm = Mock()
        mock_response = Mock()
        mock_response.content = json.dumps({
            "title": "Refined",
            "description": "Desc",
            "priority": "Medium",
            "story_points": 3,
            "acceptance_criteria": ["AC1"]
        })
        mock_llm.invoke.return_value = mock_response
        mock_create_llm.return_value = mock_llm

        agent = StoryEnhancementAgent()

        state = {
            "story": {"title": "Original"},
            "current_story": {"title": "Original"},
            "messages": [],
            "prd_content": ""
        }

        result = agent._refine_story(state)

        assert result["current_story"]["title"] == "Refined"

    @patch('src.story_agent.LLMProvider.create_llm')
    def test_enhance_story_without_user_message(self, mock_create_llm):
        """Test enhance_story without user message."""
        mock_llm = Mock()
        mock_response = Mock()
        mock_response.content = json.dumps({
            "title": "Enhanced",
            "description": "Desc",
            "priority": "High",
            "story_points": 5,
            "acceptance_criteria": ["AC1"]
        })
        mock_llm.invoke.return_value = mock_response
        mock_create_llm.return_value = mock_llm

        agent = StoryEnhancementAgent()

        story = {"title": "Original", "description": "Desc"}

        result = agent.enhance_story(
            story=story,
            action="refine",
            session_id="test-session",
            user_message=None
        )

        assert "enhancement" in result
