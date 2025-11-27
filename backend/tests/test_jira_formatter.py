"""Unit tests for src/jira_formatter.py."""

import tempfile
from pathlib import Path
import pytest
from src.jira_formatter import JiraFormatter


class TestJiraFormatter:
    """Test cases for JiraFormatter class."""

    def test_format_basic_structure(self):
        """Test formatting basic JIRA structure."""
        formatter = JiraFormatter()
        jira_data = {
            "project_name": "Test Project",
            "epics": [
                {
                    "title": "Epic 1",
                    "description": "Epic description",
                    "priority": "High",
                    "labels": ["backend", "api"],
                    "stories": [
                        {
                            "title": "Story 1",
                            "description": "Story description",
                            "priority": "Medium",
                            "type": "Story",
                            "labels": ["feature"],
                            "story_points": 5,
                            "acceptance_criteria": ["AC1", "AC2"]
                        }
                    ]
                }
            ]
        }

        result = formatter.format(jira_data)

        assert result["project_name"] == "Test Project"
        assert "metadata" in result
        assert len(result["epics"]) == 1
        assert result["epics"][0]["title"] == "Epic 1"
        assert len(result["epics"][0]["stories"]) == 1

    def test_format_with_prd_content(self):
        """Test formatting with PRD content."""
        formatter = JiraFormatter()
        jira_data = {
            "project_name": "Test",
            "epics": [
                {
                    "title": "Epic",
                    "stories": [{"title": "Story"}]
                }
            ]
        }
        prd_content = "Original PRD content"

        result = formatter.format(jira_data, prd_content=prd_content)

        assert result["prd_content"] == prd_content

    def test_format_invalid_data_type(self):
        """Test formatting with invalid data type."""
        formatter = JiraFormatter()

        with pytest.raises(ValueError, match="JIRA data must be a dictionary"):
            formatter.format("invalid_data")

    def test_format_invalid_epics_type(self):
        """Test formatting with invalid epics type."""
        formatter = JiraFormatter()
        jira_data = {
            "project_name": "Test",
            "epics": "not_a_list"
        }

        with pytest.raises((ValueError, AttributeError)):
            formatter.format(jira_data)

    def test_format_missing_epic_title(self):
        """Test formatting with missing epic title."""
        formatter = JiraFormatter()
        jira_data = {
            "project_name": "Test",
            "epics": [
                {
                    "description": "Epic without title",
                    "stories": [{"title": "Story"}]
                }
            ]
        }

        result = formatter.format(jira_data)
        assert result["epics"][0]["title"] == "Untitled Epic"

    def test_format_epic_without_stories(self):
        """Test formatting epic without stories raises error."""
        formatter = JiraFormatter()
        jira_data = {
            "project_name": "Test",
            "epics": [
                {
                    "title": "Epic",
                    "stories": []
                }
            ]
        }

        with pytest.raises(ValueError, match="must have at least one story"):
            formatter.format(jira_data)

    def test_normalize_priority_high(self):
        """Test normalizing high priority values."""
        formatter = JiraFormatter()

        assert formatter._normalize_priority("high") == "High"
        assert formatter._normalize_priority("critical") == "High"
        assert formatter._normalize_priority("urgent") == "High"
        assert formatter._normalize_priority("P0") == "High"
        assert formatter._normalize_priority("p1") == "High"

    def test_normalize_priority_low(self):
        """Test normalizing low priority values."""
        formatter = JiraFormatter()

        assert formatter._normalize_priority("low") == "Low"
        assert formatter._normalize_priority("minor") == "Low"
        assert formatter._normalize_priority("P3") == "Low"
        assert formatter._normalize_priority("p4") == "Low"

    def test_normalize_priority_medium(self):
        """Test normalizing medium priority values."""
        formatter = JiraFormatter()

        assert formatter._normalize_priority("medium") == "Medium"
        assert formatter._normalize_priority("normal") == "Medium"
        assert formatter._normalize_priority("p2") == "Medium"

    def test_normalize_type_task(self):
        """Test normalizing task type."""
        formatter = JiraFormatter()

        assert formatter._normalize_type("task") == "Task"
        assert formatter._normalize_type("chore") == "Task"
        assert formatter._normalize_type("technical") == "Task"

    def test_normalize_type_bug(self):
        """Test normalizing bug type."""
        formatter = JiraFormatter()

        assert formatter._normalize_type("bug") == "Bug"
        assert formatter._normalize_type("defect") == "Bug"
        assert formatter._normalize_type("issue") == "Bug"
        assert formatter._normalize_type("fix") == "Bug"

    def test_normalize_type_story(self):
        """Test normalizing story type."""
        formatter = JiraFormatter()

        assert formatter._normalize_type("story") == "Story"
        assert formatter._normalize_type("feature") == "Story"
        assert formatter._normalize_type("unknown") == "Story"

    def test_format_labels_from_list(self):
        """Test formatting labels from list."""
        formatter = JiraFormatter()

        result = formatter._format_labels(["label1", "label2", "label3"])
        assert result == ["label1", "label2", "label3"]

    def test_format_labels_from_string(self):
        """Test formatting labels from comma-separated string."""
        formatter = JiraFormatter()

        result = formatter._format_labels("label1, label2, label3")
        assert result == ["label1", "label2", "label3"]

    def test_format_labels_from_semicolon_string(self):
        """Test formatting labels from semicolon-separated string."""
        formatter = JiraFormatter()

        result = formatter._format_labels("label1; label2; label3")
        assert result == ["label1", "label2", "label3"]

    def test_format_labels_empty(self):
        """Test formatting empty labels."""
        formatter = JiraFormatter()

        assert formatter._format_labels([]) == []
        assert formatter._format_labels("") == []
        assert formatter._format_labels(None) == []

    def test_format_acceptance_criteria_from_list(self):
        """Test formatting acceptance criteria from list."""
        formatter = JiraFormatter()
        story = {
            "title": "Story",
            "acceptance_criteria": ["AC1", "AC2", "AC3"]
        }

        result = formatter._format_story(story)
        assert result["acceptance_criteria"] == ["AC1", "AC2", "AC3"]

    def test_format_acceptance_criteria_from_string(self):
        """Test formatting acceptance criteria from string."""
        formatter = JiraFormatter()
        story = {
            "title": "Story",
            "acceptance_criteria": "AC1\nAC2\nAC3"
        }

        result = formatter._format_story(story)
        assert "AC1" in result["acceptance_criteria"]
        assert "AC2" in result["acceptance_criteria"]
        assert "AC3" in result["acceptance_criteria"]

    def test_format_story_points_valid(self):
        """Test formatting valid story points."""
        formatter = JiraFormatter()
        story = {
            "title": "Story",
            "story_points": 5
        }

        result = formatter._format_story(story)
        assert result["story_points"] == 5

    def test_format_story_points_invalid(self):
        """Test formatting invalid story points."""
        formatter = JiraFormatter()
        story = {
            "title": "Story",
            "story_points": 4  # Not a Fibonacci number
        }

        result = formatter._format_story(story)
        assert "story_points" not in result

    def test_create_metadata(self):
        """Test metadata creation."""
        formatter = JiraFormatter()
        jira_data = {
            "epics": [
                {
                    "stories": [{"title": "S1"}, {"title": "S2"}]
                },
                {
                    "stories": [{"title": "S3"}]
                }
            ]
        }

        metadata = formatter._create_metadata(jira_data)

        assert metadata["epic_count"] == 2
        assert metadata["story_count"] == 3
        assert "generated_at" in metadata
        assert metadata["version"] == "1.0"

    def test_to_jira_import_format(self):
        """Test converting to JIRA import format."""
        formatter = JiraFormatter()
        data = {
            "epics": [
                {
                    "title": "Epic 1",
                    "description": "Epic desc",
                    "priority": "High",
                    "labels": ["backend"],
                    "stories": [
                        {
                            "title": "Story 1",
                            "description": "Story desc",
                            "priority": "Medium",
                            "type": "Story",
                            "labels": ["feature"],
                            "story_points": 5,
                            "acceptance_criteria": ["AC1", "AC2"]
                        }
                    ]
                }
            ]
        }

        rows = formatter.to_jira_import_format(data)

        assert len(rows) == 2  # 1 epic + 1 story
        assert rows[0]["Issue Type"] == "Epic"
        assert rows[0]["Summary"] == "Epic 1"
        assert rows[1]["Issue Type"] == "Story"
        assert rows[1]["Summary"] == "Story 1"
        assert rows[1]["Story Points"] == 5
        assert "Epic Link" in rows[1]

    def test_export_to_csv(self):
        """Test exporting to CSV file."""
        formatter = JiraFormatter()
        data = {
            "epics": [
                {
                    "title": "Epic 1",
                    "description": "Epic desc",
                    "priority": "High",
                    "labels": [],
                    "stories": [
                        {
                            "title": "Story 1",
                            "description": "Story desc",
                            "priority": "Medium",
                            "type": "Story",
                            "labels": []
                        }
                    ]
                }
            ]
        }

        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            temp_path = f.name

        try:
            formatter.export_to_csv(data, temp_path)

            # Verify file was created and has content
            with open(temp_path, 'r') as f:
                content = f.read()
                assert "Epic 1" in content
                assert "Story 1" in content
        finally:
            Path(temp_path).unlink()

    def test_export_to_csv_empty_data(self):
        """Test exporting empty data raises error."""
        formatter = JiraFormatter()
        data = {"epics": []}

        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            temp_path = f.name

        try:
            with pytest.raises(ValueError, match="No data to export"):
                formatter.export_to_csv(data, temp_path)
        finally:
            Path(temp_path).unlink()

    def test_validate_structure_no_epics(self):
        """Test validation fails with no epics."""
        formatter = JiraFormatter()
        data = {"epics": []}

        with pytest.raises(ValueError, match="At least one epic is required"):
            formatter._validate_structure(data)

    def test_validate_structure_story_without_title(self):
        """Test validation fails with story without title."""
        formatter = JiraFormatter()
        data = {
            "epics": [
                {
                    "title": "Epic",
                    "stories": [
                        {"description": "No title"}
                    ]
                }
            ]
        }

        with pytest.raises(ValueError, match="must have a title"):
            formatter._validate_structure(data)
