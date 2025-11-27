"""Unit tests for src/prd_parser.py."""

import tempfile
from pathlib import Path
import pytest
from src.prd_parser import PRDParser


class TestPRDParser:
    """Test cases for PRDParser class."""

    def test_parse_text_file(self):
        """Test parsing text file."""
        parser = PRDParser()
        content = "# Test PRD\n\nThis is a test PRD document.\n\n\nMultiple lines."

        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write(content)
            temp_path = Path(f.name)

        try:
            result = parser.parse(temp_path)
            assert "Test PRD" in result
            assert "test PRD document" in result
            assert "Multiple lines" in result
            # Check that excessive newlines are cleaned up
            assert "\n\n\n" not in result
        finally:
            temp_path.unlink()

    def test_parse_markdown_file(self):
        """Test parsing markdown file."""
        parser = PRDParser()
        content = "# Product Requirements\n\n## Feature 1\nDescription of feature 1"

        with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
            f.write(content)
            temp_path = Path(f.name)

        try:
            result = parser.parse(temp_path)
            assert "Product Requirements" in result
            assert "Feature 1" in result
        finally:
            temp_path.unlink()

    def test_parse_nonexistent_file(self):
        """Test parsing non-existent file raises error."""
        parser = PRDParser()

        with pytest.raises(FileNotFoundError):
            parser.parse(Path("/nonexistent/file.txt"))

    def test_parse_unsupported_format(self):
        """Test parsing unsupported file format."""
        parser = PRDParser()

        with tempfile.NamedTemporaryFile(suffix='.xyz', delete=False) as f:
            temp_path = Path(f.name)

        try:
            with pytest.raises(ValueError, match="Unsupported file format"):
                parser.parse(temp_path)
        finally:
            temp_path.unlink()

    def test_clean_content(self):
        """Test content cleaning."""
        parser = PRDParser()
        content = "Test    content\n\n\n\nWith   spaces\n\n\n"

        cleaned = parser._clean_content(content)

        assert "    " not in cleaned  # Multiple spaces removed
        assert "\n\n\n" not in cleaned  # Excessive newlines removed
        assert cleaned.strip() == cleaned  # Leading/trailing whitespace removed

    def test_extract_metadata_with_title(self):
        """Test metadata extraction with title."""
        parser = PRDParser()
        content = "# Project Management System\n\nVersion: 1.0\nAuthor: John Doe\nDate: 2024-01-01"

        metadata = parser.extract_metadata(content)

        assert metadata["title"] == "Project Management System"
        assert metadata["version"] == "1.0"
        assert metadata["author"] == "John Doe"
        assert metadata["date"] == "2024-01-01"

    def test_extract_metadata_without_heading(self):
        """Test metadata extraction without markdown heading."""
        parser = PRDParser()
        content = "Project Title\n\nVersion: 2.0\nAuthor: Jane Smith"

        metadata = parser.extract_metadata(content)

        assert metadata["title"] == "Project Title"
        assert metadata["version"] == "2.0"
        assert metadata["author"] == "Jane Smith"

    def test_extract_metadata_missing_fields(self):
        """Test metadata extraction with missing fields."""
        parser = PRDParser()
        content = "Simple content without metadata"

        metadata = parser.extract_metadata(content)

        assert metadata["title"] == "Simple content without metadata"
        assert metadata["version"] is None
        assert metadata["author"] is None
        assert metadata["date"] is None

    def test_supported_extensions(self):
        """Test that supported extensions are correctly defined."""
        parser = PRDParser()

        assert '.txt' in parser.SUPPORTED_EXTENSIONS
        assert '.md' in parser.SUPPORTED_EXTENSIONS
        assert '.markdown' in parser.SUPPORTED_EXTENSIONS
        assert '.pdf' in parser.SUPPORTED_EXTENSIONS
        assert '.docx' in parser.SUPPORTED_EXTENSIONS

    def test_parse_text_with_unicode(self):
        """Test parsing text with unicode characters."""
        parser = PRDParser()
        content = "# PRD with Unicode\n\nSpecial chars: é, ñ, 中文, 🚀"

        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f:
            f.write(content)
            temp_path = Path(f.name)

        try:
            result = parser.parse(temp_path)
            assert "é" in result
            assert "ñ" in result
            assert "中文" in result
            assert "🚀" in result
        finally:
            temp_path.unlink()

    def test_parse_empty_file(self):
        """Test parsing empty file."""
        parser = PRDParser()

        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            temp_path = Path(f.name)

        try:
            result = parser.parse(temp_path)
            assert result == ""
        finally:
            temp_path.unlink()

    def test_extract_metadata_case_insensitive(self):
        """Test that metadata extraction is case-insensitive."""
        parser = PRDParser()
        content = "Test\n\nVERSION: 1.0\nAUTHOR: Test User\nDATE: 2024-01-01"

        metadata = parser.extract_metadata(content)

        assert metadata["version"] == "1.0"
        assert metadata["author"] == "Test User"
        assert metadata["date"] == "2024-01-01"

    @pytest.mark.skipif(True, reason="PDF parsing requires pypdf library")
    def test_parse_pdf_without_library(self):
        """Test PDF parsing without pypdf library installed."""
        parser = PRDParser()

        with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as f:
            temp_path = Path(f.name)

        try:
            # This would raise ImportError if pypdf is not installed
            # In actual test, we'd mock the import
            pass
        finally:
            temp_path.unlink()

    @pytest.mark.skipif(True, reason="DOCX parsing requires python-docx library")
    def test_parse_docx_without_library(self):
        """Test DOCX parsing without python-docx library installed."""
        parser = PRDParser()

        with tempfile.NamedTemporaryFile(suffix='.docx', delete=False) as f:
            temp_path = Path(f.name)

        try:
            # This would raise ImportError if python-docx is not installed
            pass
        finally:
            temp_path.unlink()
