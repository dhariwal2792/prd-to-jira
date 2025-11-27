"""LangGraph agent for interactive story refinement and enhancements."""

import os
from typing import Dict, Any, List, Literal, Annotated, Optional
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import MemorySaver
from typing_extensions import TypedDict

from src.llm_provider import LLMProvider


class AgentState(TypedDict):
    """State for the story enhancement agent."""
    messages: Annotated[list, add_messages]
    story: Dict[str, Any]  # Original story from main JIRA data
    current_story: Dict[str, Any]  # Working version with accumulated enhancements
    epic_context: Dict[str, Any]
    all_stories: List[Dict[str, Any]]
    prd_content: str
    action: Literal["refine", "split", "dependencies", "acceptance_criteria"]
    result: Dict[str, Any]


class StoryEnhancementAgent:
    """Agent for enhancing JIRA stories using LangGraph."""

    def __init__(
        self,
        provider: Literal["ollama", "gemini"] = "ollama",
        model: Optional[str] = None,
        temperature: float = 0.7,
        **kwargs
    ):
        """Initialize the story enhancement agent.

        Args:
            provider: LLM provider to use ("ollama" or "gemini")
            model: Model name (provider-specific)
            temperature: Temperature for generation
            **kwargs: Additional provider-specific arguments (e.g., host for Ollama)
        """
        self.provider = provider
        self.model = model
        self.temperature = temperature

        # Initialize LLM using the provider factory
        self.llm = LLMProvider.create_llm(
            provider=provider,
            model=model,
            temperature=temperature,
            **kwargs
        )

        # Initialize memory for conversation history
        self.memory = MemorySaver()

        # Build the graph with memory
        self.graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        """Build the LangGraph workflow."""
        workflow = StateGraph(AgentState)

        # Add nodes
        workflow.add_node("router", self._route_action)
        workflow.add_node("refine_story", self._refine_story)
        workflow.add_node("split_story", self._split_story)
        workflow.add_node("map_dependencies", self._map_dependencies)
        workflow.add_node("enhance_acceptance_criteria", self._enhance_acceptance_criteria)

        # Add edges
        workflow.add_edge(START, "router")
        workflow.add_conditional_edges(
            "router",
            self._determine_next_node,
            {
                "refine": "refine_story",
                "split": "split_story",
                "dependencies": "map_dependencies",
                "acceptance_criteria": "enhance_acceptance_criteria"
            }
        )
        workflow.add_edge("refine_story", END)
        workflow.add_edge("split_story", END)
        workflow.add_edge("map_dependencies", END)
        workflow.add_edge("enhance_acceptance_criteria", END)

        # Compile with memory checkpointer
        return workflow.compile(checkpointer=self.memory)

    def _route_action(self, state: AgentState) -> AgentState:
        """Route to the appropriate action."""
        return state

    def _determine_next_node(self, state: AgentState) -> str:
        """Determine which node to execute next based on action."""
        return state["action"]

    def _refine_story(self, state: AgentState) -> AgentState:
        """Refine story based on user feedback."""
        # Use current_story (working version) instead of original story
        current_story = state.get("current_story", state["story"])
        messages = state.get("messages", [])
        prd_content = state.get("prd_content", "")

        user_feedback = messages[-1].content if messages else "Improve the story"

        prd_context = f"\n\nOriginal PRD Context:\n{prd_content[:2000]}..." if prd_content else ""

        prompt = f"""You are a product manager expert. Refine the following JIRA story based on user feedback.
{prd_context}

Current Story:
Title: {current_story.get('title', '')}
Description: {current_story.get('description', '')}
Priority: {current_story.get('priority', '')}
Story Points: {current_story.get('story_points', '')}
Acceptance Criteria:
{chr(10).join(f"- {ac}" for ac in current_story.get('acceptance_criteria', []))}

User Feedback: {user_feedback}

When refining, ensure the story aligns with the original PRD requirements above.

Provide an improved version of the story. Return ONLY valid JSON with this structure:
{{
  "title": "improved title",
  "description": "improved description",
  "priority": "High|Medium|Low",
  "story_points": number,
  "acceptance_criteria": ["criterion1", "criterion2"],
  "changes_made": "Brief description of what was improved"
}}"""

        response = self.llm.invoke(prompt)
        enhancement = self._parse_json_response(response.content)

        # Update current_story with refinements
        updated_story = current_story.copy()
        if 'title' in enhancement:
            updated_story['title'] = enhancement['title']
        if 'description' in enhancement:
            updated_story['description'] = enhancement['description']
        if 'priority' in enhancement:
            updated_story['priority'] = enhancement['priority']
        if 'story_points' in enhancement:
            updated_story['story_points'] = enhancement['story_points']
        if 'acceptance_criteria' in enhancement:
            updated_story['acceptance_criteria'] = enhancement['acceptance_criteria']

        # Store both the enhancement details and updated working story
        state["result"] = enhancement
        state["current_story"] = updated_story
        return state

    def _split_story(self, state: AgentState) -> AgentState:
        """Split a large story into smaller sub-stories."""
        story = state["story"]

        prompt = f"""You are a product manager expert. Split the following large JIRA story into smaller, manageable sub-stories.

Original Story:
Title: {story.get('title', '')}
Description: {story.get('description', '')}
Story Points: {story.get('story_points', '')}
Acceptance Criteria:
{chr(10).join(f"- {ac}" for ac in story.get('acceptance_criteria', []))}

Guidelines:
- Each sub-story should be independently deliverable
- Story points should sum up to the original (approximately)
- Maintain clear relationships between sub-stories
- Each should have its own acceptance criteria

Return ONLY valid JSON with this structure:
{{
  "sub_stories": [
    {{
      "title": "sub-story title",
      "description": "description",
      "priority": "High|Medium|Low",
      "story_points": number,
      "acceptance_criteria": ["criterion1", "criterion2"],
      "sequence": number
    }}
  ],
  "split_rationale": "Why this story was split this way"
}}"""

        response = self.llm.invoke(prompt)
        result = self._parse_json_response(response.content)

        state["result"] = result
        return state

    def _map_dependencies(self, state: AgentState) -> AgentState:
        """Identify dependencies between the story and other stories."""
        # Use current_story (working version)
        current_story = state.get("current_story", state["story"])
        epic_context = state.get("epic_context", {})
        all_stories = state.get("all_stories", [])

        # Create context of other stories
        other_stories_text = "\n".join([
            f"{i+1}. {s.get('title', '')} (Priority: {s.get('priority', '')}, Points: {s.get('story_points', '')})"
            for i, s in enumerate(all_stories) if s.get('title') != current_story.get('title')
        ])

        prompt = f"""You are a product manager expert. Analyze dependencies for the given story.

Epic Context:
Title: {epic_context.get('title', '')}
Description: {epic_context.get('description', '')}

Target Story:
Title: {current_story.get('title', '')}
Description: {current_story.get('description', '')}

Other Stories in Epic:
{other_stories_text}

Identify:
1. Stories that must be completed BEFORE this one (blockers)
2. Stories that depend on this one (blocked by this)
3. Stories that can be worked on in parallel
4. Recommended implementation order

Return ONLY valid JSON with this structure:
{{
  "blockers": [
    {{
      "story_title": "title of blocking story",
      "reason": "why it blocks this story"
    }}
  ],
  "blocks": [
    {{
      "story_title": "title of blocked story",
      "reason": "why this story blocks it"
    }}
  ],
  "parallel_work": ["story title 1", "story title 2"],
  "recommended_order": number,
  "dependency_notes": "Additional context about dependencies"
}}"""

        response = self.llm.invoke(prompt)
        enhancement = self._parse_json_response(response.content)

        # Update current_story with dependencies
        updated_story = current_story.copy()
        updated_story['dependencies'] = {
            'blockers': enhancement.get('blockers', []),
            'blocks': enhancement.get('blocks', []),
            'parallel_work': enhancement.get('parallel_work', []),
            'recommended_order': enhancement.get('recommended_order'),
            'dependency_notes': enhancement.get('dependency_notes', '')
        }

        state["result"] = enhancement
        state["current_story"] = updated_story
        return state

    def _enhance_acceptance_criteria(self, state: AgentState) -> AgentState:
        """Generate or enhance acceptance criteria for the story."""
        # Use current_story (working version)
        current_story = state.get("current_story", state["story"])
        messages = state.get("messages", [])

        user_requirements = messages[-1].content if messages else "Make them more detailed and testable"

        current_ac = current_story.get('acceptance_criteria', [])
        ac_text = "\n".join(f"- {ac}" for ac in current_ac) if current_ac else "None"

        prompt = f"""You are a product manager and QA expert. Enhance the acceptance criteria for this story.

Story:
Title: {current_story.get('title', '')}
Description: {current_story.get('description', '')}

Current Acceptance Criteria:
{ac_text}

User Requirements: {user_requirements}

Generate comprehensive, testable acceptance criteria following these principles:
- Specific and measurable
- Testable (can be verified)
- Clear pass/fail conditions
- Cover happy path and edge cases
- Include non-functional requirements if relevant

Return ONLY valid JSON with this structure:
{{
  "acceptance_criteria": [
    "Given [context], When [action], Then [outcome]",
    "Additional specific criteria..."
  ],
  "test_scenarios": [
    {{
      "scenario": "Brief description",
      "steps": ["step 1", "step 2"],
      "expected_result": "What should happen"
    }}
  ],
  "edge_cases": ["edge case 1", "edge case 2"]
}}"""

        response = self.llm.invoke(prompt)
        enhancement = self._parse_json_response(response.content)

        # Update current_story with enhanced acceptance criteria
        updated_story = current_story.copy()
        if 'acceptance_criteria' in enhancement:
            updated_story['acceptance_criteria'] = enhancement['acceptance_criteria']
        if 'test_scenarios' in enhancement:
            updated_story['test_scenarios'] = enhancement['test_scenarios']
        if 'edge_cases' in enhancement:
            updated_story['edge_cases'] = enhancement['edge_cases']

        state["result"] = enhancement
        state["current_story"] = updated_story
        return state

    def _parse_json_response(self, response: str) -> Dict[str, Any]:
        """Parse JSON from LLM response."""
        import json
        import re

        # Clean up response
        response = response.strip()

        # Remove markdown code blocks if present
        if response.startswith('```'):
            lines = response.split('\n')
            json_lines = []
            in_code_block = False

            for line in lines:
                if line.strip().startswith('```'):
                    in_code_block = not in_code_block
                    continue
                if in_code_block or not line.strip().startswith('```'):
                    json_lines.append(line)

            response = '\n'.join(json_lines).strip()

        # Try to parse
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            # Try to find JSON in text
            start_idx = response.find('{')
            end_idx = response.rfind('}')

            if start_idx != -1 and end_idx != -1:
                json_str = response[start_idx:end_idx + 1]
                return json.loads(json_str)

            # Fallback: return error
            return {"error": "Could not parse JSON response", "raw": response}

    def enhance_story(
        self,
        story: Dict[str, Any],
        action: Literal["refine", "split", "dependencies", "acceptance_criteria"],
        session_id: str,
        epic_context: Dict[str, Any] = None,
        all_stories: List[Dict[str, Any]] = None,
        prd_content: str = None,
        user_message: str = None
    ) -> Dict[str, Any]:
        """Enhance a story using the specified action with conversation memory.

        Args:
            story: The story to enhance (from main JIRA data)
            action: Type of enhancement to perform
            session_id: Session ID for conversation history
            epic_context: Context about the epic containing this story
            all_stories: All stories in the epic (for dependency mapping)
            prd_content: Original PRD content for context
            user_message: Optional user message for refinement

        Returns:
            Dictionary with enhancement results and current working story
        """
        # Use session_id as thread_id for conversation memory
        config = {"configurable": {"thread_id": session_id}}

        # Try to get existing state from the graph to check if this is a continuation
        state_snapshot = None
        checkpoint_exists = False
        try:
            state_snapshot = self.graph.get_state(config)
            # Check if there's a valid checkpoint with values
            if state_snapshot and state_snapshot.values and state_snapshot.values.get("current_story"):
                checkpoint_exists = True
        except Exception as e:
            checkpoint_exists = False

        # Get the previous state if it exists
        previous_story = None
        if checkpoint_exists:
            previous_story = state_snapshot.values.get("current_story", story)

            # Continue from checkpoint - update action and messages, keep current_story from checkpoint
            input_update = {
                "messages": [{"role": "user", "content": user_message or ""}] if user_message else [],
                "story": story,  # Keep passing original story for reference
                "epic_context": epic_context or {},
                "all_stories": all_stories or [],
                "prd_content": prd_content or "",
                "action": action,
                # Don't pass current_story - it will come from checkpoint automatically
            }
            final_state = self.graph.invoke(input_update, config)
        else:
            # First call - initialize complete state
            previous_story = story.copy()  # On first call, previous state is the original story

            initial_state = AgentState(
                messages=[{"role": "user", "content": user_message or ""}] if user_message else [],
                story=story,  # Original from main JIRA data
                current_story=story.copy(),  # Start with original story
                epic_context=epic_context or {},
                all_stories=all_stories or [],
                prd_content=prd_content or "",
                action=action,
                result={}
            )
            final_state = self.graph.invoke(initial_state, config)

        # Return enhancement details, current working story, and previous state
        return {
            "enhancement": final_state["result"],
            "current_story": final_state.get("current_story", story),
            "previous_story": previous_story
        }
