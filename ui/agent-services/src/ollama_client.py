"""Ollama client for generating JIRA structures from PRD content."""

import json
import requests
from typing import Dict, Any, Optional
from .config import Config


class OllamaClient:
    """Client for interacting with Ollama API."""

    def __init__(self, host: str = "http://localhost:11434", model: str = "qwen3:8b"):
        """Initialize Ollama client.

        Args:
            host: Ollama server URL
            model: Model name to use for generation
        """
        self.host = host.rstrip('/')
        self.model = model
        self.api_url = f"{self.host}/api/generate"

    def generate_jira_structure(self, prd_content: str, config: Config) -> Dict[str, Any]:
        """Generate JIRA structure from PRD content.

        Args:
            prd_content: Content of the PRD document
            config: Application configuration

        Returns:
            Dictionary containing JIRA structure

        Raises:
            Exception: If Ollama API call fails
        """
        prompt = self._build_prompt(prd_content, config)

        try:
            response = self._call_ollama(prompt, config)
            jira_structure = self._parse_response(response)
            return jira_structure
        except Exception as e:
            raise Exception(f"Failed to generate JIRA structure: {str(e)}")

    def _build_prompt(self, prd_content: str, config: Config) -> str:
        """Build prompt for Ollama.

        Args:
            prd_content: PRD document content
            config: Application configuration

        Returns:
            Formatted prompt string
        """
        if config.custom_prompt:
            return config.custom_prompt.replace('{prd_content}', prd_content)

        acceptance_criteria_instruction = ""
        if config.include_acceptance_criteria:
            acceptance_criteria_instruction = """
- Each story must include detailed acceptance criteria as a list
- Acceptance criteria should be specific, measurable, and testable"""

        story_points_instruction = ""
        if config.include_story_points:
            story_points_instruction = """
- Estimate story points for each story (1, 2, 3, 5, 8, 13, 21)
- Base estimates on complexity and effort required"""

        prompt = f"""You are a product management expert. Analyze the following Product Requirements Document (PRD) and convert it into a structured JIRA format with epics and stories.

PRD Content:
{prd_content}

Instructions:
1. Identify major features or themes and create epics for them
2. Break down each epic into detailed user stories
3. Each epic should have:
   - title: Clear, concise epic title
   - description: Detailed description of the epic scope
   - priority: High, Medium, or Low
   - labels: Relevant tags or categories

4. Each story should have:
   - title: User story format (As a [user], I want [feature] so that [benefit])
   - description: Detailed description of the story
   - priority: High, Medium, or Low
   - type: Story, Task, or Bug
   - labels: Relevant tags or categories{acceptance_criteria_instruction}{story_points_instruction}

Output Requirements:
- Respond ONLY with valid JSON
- Do not include any markdown formatting or code blocks
- Use the exact structure shown below
- Ensure all JSON is properly escaped and formatted

Expected JSON Structure:
{{
  "project_name": "Extracted or inferred project name",
  "epics": [
    {{
      "title": "Epic title",
      "description": "Epic description",
      "priority": "High|Medium|Low",
      "labels": ["label1", "label2"],
      "stories": [
        {{
          "title": "Story title in user story format",
          "description": "Detailed story description",
          "priority": "High|Medium|Low",
          "type": "Story|Task|Bug",
          "acceptance_criteria": ["criterion1", "criterion2"],
          "story_points": 5,
          "labels": ["label1", "label2"]
        }}
      ]
    }}
  ]
}}

Now, analyze the PRD and provide the JIRA structure in the exact JSON format specified above. Remember: respond with ONLY the JSON, no other text or formatting."""

        return prompt

    def _call_ollama(self, prompt: str, config: Config) -> str:
        """Call Ollama API.

        Args:
            prompt: Prompt to send to Ollama
            config: Application configuration

        Returns:
            Generated response text

        Raises:
            Exception: If API call fails
        """
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": config.temperature,
                "num_predict": config.max_tokens
            }
        }

        try:
            response = requests.post(
                self.api_url,
                json=payload,
                timeout=300  # 5 minute timeout for large documents
            )
            response.raise_for_status()

            result = response.json()
            return result.get('response', '')

        except requests.exceptions.ConnectionError:
            raise Exception(
                f"Cannot connect to Ollama at {self.host}. "
                "Make sure Ollama is running (try: ollama serve)"
            )
        except requests.exceptions.Timeout:
            raise Exception("Ollama request timed out. Try with a smaller document.")
        except requests.exceptions.RequestException as e:
            raise Exception(f"Ollama API error: {str(e)}")

    def _parse_response(self, response: str) -> Dict[str, Any]:
        """Parse Ollama response to extract JSON.

        Args:
            response: Raw response from Ollama

        Returns:
            Parsed JSON structure

        Raises:
            ValueError: If response cannot be parsed as JSON
        """
        # Try to extract JSON from response
        response = response.strip()

        # Remove markdown code blocks if present
        if response.startswith('```'):
            # Find the actual JSON content
            lines = response.split('\n')
            json_lines = []
            in_code_block = False

            for line in lines:
                if line.strip().startswith('```'):
                    in_code_block = not in_code_block
                    continue
                if in_code_block or (not line.strip().startswith('```')):
                    json_lines.append(line)

            response = '\n'.join(json_lines).strip()

        # Try to find JSON object in the response
        try:
            # First, try parsing the whole response
            return json.loads(response)
        except json.JSONDecodeError:
            # Try to find JSON within the text
            start_idx = response.find('{')
            end_idx = response.rfind('}')

            if start_idx != -1 and end_idx != -1:
                json_str = response[start_idx:end_idx + 1]
                try:
                    return json.loads(json_str)
                except json.JSONDecodeError:
                    pass

            raise ValueError(
                "Could not parse valid JSON from Ollama response. "
                "The model may not have followed the output format instructions."
            )

    def test_connection(self) -> bool:
        """Test connection to Ollama server.

        Returns:
            True if connection successful, False otherwise
        """
        try:
            response = requests.get(f"{self.host}/api/tags", timeout=5)
            return response.status_code == 200
        except:
            return False

    def list_models(self) -> list:
        """List available Ollama models.

        Returns:
            List of available model names
        """
        try:
            response = requests.get(f"{self.host}/api/tags", timeout=5)
            response.raise_for_status()
            data = response.json()
            return [model['name'] for model in data.get('models', [])]
        except:
            return []
