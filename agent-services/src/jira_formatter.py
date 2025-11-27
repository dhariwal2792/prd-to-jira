"""JIRA output formatter for structuring and validating JIRA data."""

from typing import Dict, Any, List
import json
from datetime import datetime


class JiraFormatter:
    """Formatter for JIRA output structure."""

    def format(self, jira_data: Dict[str, Any], prd_content: str = None) -> Dict[str, Any]:
        """Format and validate JIRA structure.

        Args:
            jira_data: Raw JIRA data from Ollama
            prd_content: Original PRD content (optional)

        Returns:
            Formatted and validated JIRA structure

        Raises:
            ValueError: If data structure is invalid
        """
        if not isinstance(jira_data, dict):
            raise ValueError("JIRA data must be a dictionary")

        formatted = {
            "metadata": self._create_metadata(jira_data),
            "project_name": jira_data.get("project_name", "Unnamed Project"),
            "epics": []
        }

        # Add PRD content if provided
        if prd_content:
            formatted["prd_content"] = prd_content

        epics = jira_data.get("epics", [])
        if not isinstance(epics, list):
            raise ValueError("'epics' must be a list")

        for epic in epics:
            formatted_epic = self._format_epic(epic)
            formatted["epics"].append(formatted_epic)

        # Validate the structure
        self._validate_structure(formatted)

        return formatted

    def _create_metadata(self, jira_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create metadata for the JIRA output.

        Args:
            jira_data: Raw JIRA data

        Returns:
            Metadata dictionary
        """
        epic_count = len(jira_data.get("epics", []))
        story_count = sum(
            len(epic.get("stories", []))
            for epic in jira_data.get("epics", [])
        )

        return {
            "generated_at": datetime.utcnow().isoformat() + "Z",
            "epic_count": epic_count,
            "story_count": story_count,
            "version": "1.0"
        }

    def _format_epic(self, epic: Dict[str, Any]) -> Dict[str, Any]:
        """Format a single epic.

        Args:
            epic: Raw epic data

        Returns:
            Formatted epic structure
        """
        if not isinstance(epic, dict):
            raise ValueError("Epic must be a dictionary")

        formatted_epic = {
            "title": str(epic.get("title", "Untitled Epic")),
            "description": str(epic.get("description", "")),
            "priority": self._normalize_priority(epic.get("priority", "Medium")),
            "labels": self._format_labels(epic.get("labels", [])),
            "stories": []
        }

        stories = epic.get("stories", [])
        if not isinstance(stories, list):
            raise ValueError(f"Stories in epic '{formatted_epic['title']}' must be a list")

        for story in stories:
            formatted_story = self._format_story(story)
            formatted_epic["stories"].append(formatted_story)

        return formatted_epic

    def _format_story(self, story: Dict[str, Any]) -> Dict[str, Any]:
        """Format a single story.

        Args:
            story: Raw story data

        Returns:
            Formatted story structure
        """
        if not isinstance(story, dict):
            raise ValueError("Story must be a dictionary")

        formatted_story = {
            "title": str(story.get("title", "Untitled Story")),
            "description": str(story.get("description", "")),
            "priority": self._normalize_priority(story.get("priority", "Medium")),
            "type": self._normalize_type(story.get("type", "Story")),
            "labels": self._format_labels(story.get("labels", []))
        }

        # Add acceptance criteria if present
        if "acceptance_criteria" in story:
            criteria = story["acceptance_criteria"]
            if isinstance(criteria, list):
                formatted_story["acceptance_criteria"] = [str(c) for c in criteria]
            elif isinstance(criteria, str):
                # Split by newlines or semicolons
                formatted_story["acceptance_criteria"] = [
                    c.strip() for c in criteria.replace(';', '\n').split('\n')
                    if c.strip()
                ]
            else:
                formatted_story["acceptance_criteria"] = []

        # Add story points if present
        if "story_points" in story:
            try:
                points = int(story["story_points"])
                if points in [1, 2, 3, 5, 8, 13, 21]:
                    formatted_story["story_points"] = points
            except (ValueError, TypeError):
                pass  # Skip invalid story points

        return formatted_story

    def _normalize_priority(self, priority: str) -> str:
        """Normalize priority value.

        Args:
            priority: Priority string

        Returns:
            Normalized priority (High, Medium, or Low)
        """
        priority_lower = str(priority).lower().strip()

        if priority_lower in ['high', 'critical', 'urgent', 'p0', 'p1']:
            return "High"
        elif priority_lower in ['low', 'minor', 'p3', 'p4']:
            return "Low"
        else:
            return "Medium"

    def _normalize_type(self, story_type: str) -> str:
        """Normalize story type.

        Args:
            story_type: Story type string

        Returns:
            Normalized type (Story, Task, or Bug)
        """
        type_lower = str(story_type).lower().strip()

        if type_lower in ['task', 'chore', 'technical']:
            return "Task"
        elif type_lower in ['bug', 'defect', 'issue', 'fix']:
            return "Bug"
        else:
            return "Story"

    def _format_labels(self, labels: Any) -> List[str]:
        """Format labels list.

        Args:
            labels: Labels data (list or string)

        Returns:
            List of label strings
        """
        if isinstance(labels, list):
            return [str(label).strip() for label in labels if label]
        elif isinstance(labels, str):
            # Split by comma or semicolon
            return [
                label.strip()
                for label in labels.replace(';', ',').split(',')
                if label.strip()
            ]
        else:
            return []

    def _validate_structure(self, data: Dict[str, Any]) -> None:
        """Validate the JIRA structure.

        Args:
            data: Formatted JIRA data

        Raises:
            ValueError: If structure is invalid
        """
        if not data.get("epics"):
            raise ValueError("At least one epic is required")

        for epic in data["epics"]:
            if not epic.get("title"):
                raise ValueError("Each epic must have a title")

            if not epic.get("stories"):
                raise ValueError(f"Epic '{epic['title']}' must have at least one story")

            for story in epic["stories"]:
                if not story.get("title"):
                    raise ValueError(
                        f"Each story in epic '{epic['title']}' must have a title"
                    )

    def to_jira_import_format(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Convert to JIRA CSV import format.

        Args:
            data: Formatted JIRA data

        Returns:
            List of flat dictionaries suitable for CSV export
        """
        rows = []

        for epic in data.get("epics", []):
            # Add epic row
            epic_row = {
                "Issue Type": "Epic",
                "Summary": epic["title"],
                "Description": epic["description"],
                "Priority": epic["priority"],
                "Labels": ";".join(epic["labels"])
            }
            rows.append(epic_row)

            epic_key = f"EPIC-{len(rows)}"

            # Add story rows
            for story in epic.get("stories", []):
                story_row = {
                    "Issue Type": story["type"],
                    "Summary": story["title"],
                    "Description": story["description"],
                    "Priority": story["priority"],
                    "Labels": ";".join(story["labels"]),
                    "Epic Link": epic_key
                }

                if "acceptance_criteria" in story:
                    story_row["Acceptance Criteria"] = "\n".join(
                        story["acceptance_criteria"]
                    )

                if "story_points" in story:
                    story_row["Story Points"] = story["story_points"]

                rows.append(story_row)

        return rows

    def export_to_csv(self, data: Dict[str, Any], output_path: str) -> None:
        """Export JIRA data to CSV format.

        Args:
            data: Formatted JIRA data
            output_path: Path to output CSV file
        """
        import csv

        rows = self.to_jira_import_format(data)

        if not rows:
            raise ValueError("No data to export")

        # Get all unique field names
        fieldnames = set()
        for row in rows:
            fieldnames.update(row.keys())

        fieldnames = sorted(list(fieldnames))

        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
