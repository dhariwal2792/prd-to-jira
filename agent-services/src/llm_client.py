"""LLM client for generating JIRA structures from PRD content using any LLM provider."""

import json
from typing import Dict, Any
from .config import Config
from .llm_provider import LLMProvider


class LLMClient:
    """Client for generating JIRA structures using any LLM provider."""

    def __init__(self, config: Config):
        """Initialize LLM client with configuration.

        Args:
            config: Application configuration with LLM provider settings
        """
        self.config = config

        # Create LLM based on configured provider
        if config.llm_provider == "ollama":
            self.llm = LLMProvider.create_llm(
                provider="ollama",
                model=config.ollama_model,
                temperature=config.temperature,
                base_url=config.ollama_host
            )
        elif config.llm_provider == "gemini":
            self.llm = LLMProvider.create_llm(
                provider="gemini",
                model=config.gemini_model,
                temperature=config.temperature
            )
        else:
            # Default to Ollama
            self.llm = LLMProvider.create_llm(
                provider="ollama",
                model=config.ollama_model,
                temperature=config.temperature,
                base_url=config.ollama_host
            )

    def generate_jira_structure(self, prd_content: str, config: Config) -> Dict[str, Any]:
        """Generate JIRA structure from PRD content.

        Args:
            prd_content: Content of the PRD document
            config: Application configuration

        Returns:
            Dictionary containing JIRA structure

        Raises:
            Exception: If LLM call fails
        """
        prompt = self._build_prompt(prd_content, config)

        try:
            response = self.llm.invoke(prompt)
            # Get content from response
            content = response.content if hasattr(response, 'content') else str(response)

            # Debug logging
            print(f"LLM Provider: {self.config.llm_provider}")
            print(f"Raw response length: {len(content)}")
            print(f"First 200 chars: {content[:200]}")

            if not content or not content.strip():
                raise ValueError("LLM returned empty response")

            jira_structure = self._parse_response(content)
            return jira_structure
        except Exception as e:
            print(f"Error generating JIRA structure: {str(e)}")
            raise Exception(f"Failed to generate JIRA structure: {str(e)}")

    def _build_prompt(self, prd_content: str, config: Config) -> str:
        """Build prompt for LLM.

        Args:
            prd_content: PRD document content
            config: Application configuration

        Returns:
            Formatted prompt string
        """
        if config.custom_prompt:
            return config.custom_prompt.format(prd_content=prd_content)

        acceptance_criteria_instruction = ""
        if config.include_acceptance_criteria:
            acceptance_criteria_instruction = """
            - Include detailed acceptance criteria for each story using Given-When-Then format
            - Each story should have 3-5 acceptance criteria"""

        story_points_instruction = ""
        if config.include_story_points:
            story_points_instruction = """
            - Estimate story points (1, 2, 3, 5, 8, 13) based on complexity
            - Consider effort, complexity, and uncertainty"""

        prompt = f"""You are a product manager expert. Analyze the following Product Requirements Document (PRD) and generate a structured JIRA breakdown.

IMPORTANT: You must respond with ONLY valid JSON. Do not include any explanatory text before or after the JSON.

PRD Content:
{prd_content}

Generate a comprehensive JIRA structure with the following:

1. Project Information:
   - Project name
   - Project description
   - Project key (3-4 uppercase letters)

2. Epics:
   - Break down the PRD into logical epics
   - Each epic should represent a major feature or capability
   - Include epic title and description

3. User Stories:
   - For each epic, create detailed user stories
   - Follow the format: "As a [user], I want to [action] so that [benefit]"
   - Include description with implementation details
   - Priority (High, Medium, Low)
   {story_points_instruction}
   {acceptance_criteria_instruction}

Output Format:
Return ONLY a valid JSON object with this exact structure. Do not include markdown code blocks, explanations, or any other text - just the raw JSON:

{{
  "project_name": "Project Name",
  "project_description": "Brief project description",
  "project_key": "PROJ",
  "epics": [
    {{
      "title": "Epic Title",
      "description": "Epic description",
      "labels": ["label1", "label2"],
      "stories": [
        {{
          "title": "As a user, I want to...",
          "description": "Detailed story description",
          "priority": "High",
          "story_points": 5,
          "acceptance_criteria": [
            "Given... When... Then...",
            "Given... When... Then..."
          ]
        }}
      ]
    }}
  ]
}}

CRITICAL: Your response must start with {{ and end with }}. Nothing else."""

        return prompt

    def _parse_response(self, response: str) -> Dict[str, Any]:
        """Parse LLM response into JIRA structure.

        Args:
            response: Raw response from LLM

        Returns:
            Parsed JIRA structure dictionary

        Raises:
            ValueError: If response cannot be parsed as JSON
        """
        # Clean up response - remove markdown code blocks if present
        cleaned = response.strip()

        if cleaned.startswith('```'):
            lines = cleaned.split('\n')
            json_lines = []
            in_code_block = False

            for line in lines:
                if line.strip().startswith('```'):
                    in_code_block = not in_code_block
                    continue
                if in_code_block or not line.strip().startswith('```'):
                    json_lines.append(line)

            cleaned = '\n'.join(json_lines).strip()

        # Try to parse JSON
        try:
            jira_structure = json.loads(cleaned)
            return jira_structure
        except json.JSONDecodeError as e:
            # Try to find JSON in the response
            start_idx = cleaned.find('{')
            end_idx = cleaned.rfind('}')

            if start_idx != -1 and end_idx != -1:
                json_str = cleaned[start_idx:end_idx + 1]
                try:
                    return json.loads(json_str)
                except json.JSONDecodeError:
                    pass

            raise ValueError(f"Failed to parse LLM response as JSON: {str(e)}\nResponse: {cleaned[:500]}")
