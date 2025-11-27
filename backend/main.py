#!/usr/bin/env python3
"""
PRD to JIRA Converter
Main application entry point that uses Ollama to convert PRD documents to JIRA format.
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Dict, Any

from src.prd_parser import PRDParser
from src.ollama_client import OllamaClient
from src.jira_formatter import JiraFormatter
from src.config import Config


def main():
    """Main application entry point."""
    parser = argparse.ArgumentParser(
        description="Convert PRD documents to JIRA epics and stories using Ollama"
    )
    parser.add_argument(
        "prd_file",
        type=str,
        help="Path to the PRD document (txt, md, or pdf)"
    )
    parser.add_argument(
        "-o", "--output",
        type=str,
        default="jira_output.json",
        help="Output JSON file path (default: jira_output.json)"
    )
    parser.add_argument(
        "-m", "--model",
        type=str,
        default="qwen3:8b",
        help="Ollama model to use (default: qwen3:8b)"
    )
    parser.add_argument(
        "--host",
        type=str,
        default="http://localhost:11434",
        help="Ollama host URL (default: http://localhost:11434)"
    )
    parser.add_argument(
        "-c", "--config",
        type=str,
        help="Path to configuration file (optional)"
    )
    parser.add_argument(
        "--pretty",
        action="store_true",
        help="Pretty print JSON output"
    )

    args = parser.parse_args()

    # Validate input file exists
    prd_path = Path(args.prd_file)
    if not prd_path.exists():
        print(f"Error: PRD file not found: {args.prd_file}", file=sys.stderr)
        sys.exit(1)

    try:
        # Load configuration
        config = Config.load(args.config) if args.config else Config()
        config.ollama_host = args.host
        config.ollama_model = args.model

        print(f"Reading PRD from: {args.prd_file}")

        # Parse PRD document
        prd_parser = PRDParser()
        prd_content = prd_parser.parse(prd_path)

        print(f"Using Ollama model: {config.ollama_model}")
        print("Generating JIRA structure with Ollama...")

        # Process with Ollama
        ollama_client = OllamaClient(
            host=config.ollama_host,
            model=config.ollama_model
        )
        jira_data = ollama_client.generate_jira_structure(prd_content, config)

        # Format output
        jira_formatter = JiraFormatter()
        formatted_output = jira_formatter.format(jira_data)

        # Write output
        output_path = Path(args.output)
        with open(output_path, 'w', encoding='utf-8') as f:
            if args.pretty:
                json.dump(formatted_output, f, indent=2, ensure_ascii=False)
            else:
                json.dump(formatted_output, f, ensure_ascii=False)

        print(f"\n✓ Successfully generated JIRA structure")
        print(f"✓ Output written to: {args.output}")

        # Print summary
        epic_count = len(formatted_output.get('epics', []))
        story_count = sum(len(epic.get('stories', [])) for epic in formatted_output.get('epics', []))
        print(f"\nSummary:")
        print(f"  - Epics: {epic_count}")
        print(f"  - Stories: {story_count}")

    except Exception as e:
        print(f"Error: {str(e)}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
