"""PRD document parser supporting multiple file formats."""

from pathlib import Path
from typing import Dict, Any
import re


class PRDParser:
    """Parser for PRD documents in various formats."""

    SUPPORTED_EXTENSIONS = {'.txt', '.md', '.markdown', '.pdf', '.docx'}

    def parse(self, file_path: Path) -> str:
        """Parse PRD document and return content as string.

        Args:
            file_path: Path to PRD document

        Returns:
            Parsed PRD content as string

        Raises:
            ValueError: If file format is not supported
            FileNotFoundError: If file does not exist
        """
        if not file_path.exists():
            raise FileNotFoundError(f"PRD file not found: {file_path}")

        extension = file_path.suffix.lower()
        if extension not in self.SUPPORTED_EXTENSIONS:
            raise ValueError(
                f"Unsupported file format: {extension}. "
                f"Supported formats: {', '.join(self.SUPPORTED_EXTENSIONS)}"
            )

        if extension == '.pdf':
            return self._parse_pdf(file_path)
        elif extension == '.docx':
            return self._parse_docx(file_path)
        else:
            return self._parse_text(file_path)

    def _parse_text(self, file_path: Path) -> str:
        """Parse text-based PRD document.

        Args:
            file_path: Path to text document

        Returns:
            Document content as string
        """
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Clean up content
        content = self._clean_content(content)
        return content

    def _parse_pdf(self, file_path: Path) -> str:
        """Parse PDF PRD document.

        Args:
            file_path: Path to PDF document

        Returns:
            Extracted text content

        Raises:
            ImportError: If pypdf is not installed
        """
        try:
            from pypdf import PdfReader
        except ImportError:
            raise ImportError(
                "pypdf is required for PDF support. "
                "Install it with: pip install pypdf"
            )

        reader = PdfReader(str(file_path))
        content = []

        for page in reader.pages:
            text = page.extract_text()
            if text:
                content.append(text)

        full_content = '\n\n'.join(content)
        return self._clean_content(full_content)

    def _parse_docx(self, file_path: Path) -> str:
        """Parse DOCX PRD document.

        Args:
            file_path: Path to DOCX document

        Returns:
            Extracted text content

        Raises:
            ImportError: If python-docx is not installed
        """
        try:
            from docx import Document
        except ImportError:
            raise ImportError(
                "python-docx is required for DOCX support. "
                "Install it with: pip install python-docx"
            )

        doc = Document(str(file_path))
        content = []

        # Extract text from paragraphs
        for paragraph in doc.paragraphs:
            text = paragraph.text.strip()
            if text:
                content.append(text)

        # Extract text from tables
        for table in doc.tables:
            for row in table.rows:
                row_text = ' | '.join(cell.text.strip() for cell in row.cells)
                if row_text:
                    content.append(row_text)

        full_content = '\n\n'.join(content)
        return self._clean_content(full_content)

    def _clean_content(self, content: str) -> str:
        """Clean and normalize document content.

        Args:
            content: Raw document content

        Returns:
            Cleaned content
        """
        # Remove excessive whitespace
        content = re.sub(r'\n{3,}', '\n\n', content)
        content = re.sub(r' +', ' ', content)

        # Remove leading/trailing whitespace
        content = content.strip()

        return content

    def extract_metadata(self, content: str) -> Dict[str, Any]:
        """Extract metadata from PRD content.

        Args:
            content: PRD document content

        Returns:
            Dictionary containing extracted metadata
        """
        metadata = {
            'title': None,
            'version': None,
            'author': None,
            'date': None
        }

        # Extract title (first heading or first line)
        title_match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
        if title_match:
            metadata['title'] = title_match.group(1).strip()
        else:
            first_line = content.split('\n')[0].strip()
            if first_line:
                metadata['title'] = first_line

        # Extract version
        version_match = re.search(r'version[:\s]+([0-9.]+)', content, re.IGNORECASE)
        if version_match:
            metadata['version'] = version_match.group(1)

        # Extract author
        author_match = re.search(r'author[:\s]+(.+?)(?:\n|$)', content, re.IGNORECASE)
        if author_match:
            metadata['author'] = author_match.group(1).strip()

        # Extract date
        date_match = re.search(r'date[:\s]+(.+?)(?:\n|$)', content, re.IGNORECASE)
        if date_match:
            metadata['date'] = date_match.group(1).strip()

        return metadata
