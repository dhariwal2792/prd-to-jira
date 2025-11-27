# PRD to JIRA Converter

A Python tool that converts Product Requirements Documents (PRD) into structured JIRA epics and stories using self-hosted Ollama LLM.

## Features

- **Multiple Format Support**: Parse PRD documents in TXT, MD, or PDF format
- **Self-Hosted AI**: Uses Ollama for local LLM processing (privacy-friendly)
- **Structured Output**: Generates well-formatted JIRA epics and stories in JSON
- **Flexible Configuration**: Customizable via command-line args or config files
- **Export Options**: JSON output with optional CSV export for JIRA import
- **Smart Parsing**: Automatically extracts epics, stories, priorities, and acceptance criteria

## Prerequisites

1. **Python 3.8+**
2. **Ollama**: Install from [ollama.ai](https://ollama.ai)
   ```bash
   # Install Ollama (macOS/Linux)
   curl -fsSL https://ollama.ai/install.sh | sh

   # Pull a model (e.g., llama3.2)
   ollama pull llama3.2

   # Start Ollama server
   ollama serve
   ```

## Installation

1. Clone or download this repository:
   ```bash
   cd prd-to-jira
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Basic Usage

```bash
python main.py path/to/your/prd.md
```

### Advanced Usage

```bash
# Specify output file
python main.py prd.md -o output.json

# Use a different Ollama model
python main.py prd.md -m llama3.1

# Use custom Ollama host
python main.py prd.md --host http://192.168.1.100:11434

# Pretty print JSON output
python main.py prd.md --pretty

# Use configuration file
python main.py prd.md -c config.json
```

### Command-Line Options

```
positional arguments:
  prd_file              Path to the PRD document (txt, md, or pdf)

optional arguments:
  -h, --help            Show help message
  -o, --output PATH     Output JSON file path (default: jira_output.json)
  -m, --model NAME      Ollama model to use (default: llama3.2)
  --host URL            Ollama host URL (default: http://localhost:11434)
  -c, --config PATH     Path to configuration file
  --pretty              Pretty print JSON output
```

## Configuration File

Create a `config.json` file for advanced settings:

```json
{
  "ollama_host": "http://localhost:11434",
  "ollama_model": "llama3.2",
  "temperature": 0.7,
  "max_tokens": 4096,
  "include_acceptance_criteria": true,
  "include_story_points": true,
  "default_epic_prefix": "EPIC",
  "default_story_prefix": "STORY"
}
```

## Output Format

The tool generates JSON with the following structure:

```json
{
  "metadata": {
    "generated_at": "2024-01-15T10:30:00Z",
    "epic_count": 2,
    "story_count": 8,
    "version": "1.0"
  },
  "project_name": "My Awesome Project",
  "epics": [
    {
      "title": "User Authentication",
      "description": "Implement secure user authentication system",
      "priority": "High",
      "labels": ["security", "authentication"],
      "stories": [
        {
          "title": "As a user, I want to sign up with email so that I can create an account",
          "description": "Implement user registration with email validation",
          "priority": "High",
          "type": "Story",
          "acceptance_criteria": [
            "User can enter email and password",
            "Email validation is performed",
            "Confirmation email is sent"
          ],
          "story_points": 5,
          "labels": ["registration", "email"]
        }
      ]
    }
  ]
}
```

## Project Structure

```
prd-to-jira/
├── main.py                 # Main application entry point
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── src/
│   ├── __init__.py        # Package initialization
│   ├── config.py          # Configuration management
│   ├── prd_parser.py      # PRD document parser
│   ├── ollama_client.py   # Ollama API client
│   └── jira_formatter.py  # JIRA output formatter
├── examples/
│   ├── sample_prd.md      # Example PRD document
│   └── sample_output.json # Example output
└── config.example.json    # Example configuration file
```

## Examples

See the `examples/` directory for:
- `sample_prd.md`: Example PRD document
- `sample_output.json`: Example generated output

## Tips for Best Results

1. **PRD Structure**: Well-structured PRDs with clear sections produce better results
2. **Model Selection**: Larger models (e.g., llama3.1:70b) provide more detailed outputs
3. **Temperature**: Lower temperature (0.3-0.5) for more consistent results
4. **Iterative Refinement**: Review and adjust the output as needed

## Troubleshooting

### Ollama Connection Issues
```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Start Ollama server
ollama serve
```

### Model Not Found
```bash
# List available models
ollama list

# Pull required model
ollama pull llama3.2
```

### PDF Support
If you encounter PDF parsing issues, ensure pypdf is installed:
```bash
pip install pypdf
```

## Advanced Features

### CSV Export for JIRA Import

You can export to CSV format suitable for JIRA import:

```python
from src.jira_formatter import JiraFormatter
import json

# Load your JSON output
with open('jira_output.json', 'r') as f:
    data = json.load(f)

# Export to CSV
formatter = JiraFormatter()
formatter.export_to_csv(data, 'jira_import.csv')
```

## Development

### Running Tests
```bash
pytest
```

### Code Formatting
```bash
black .
flake8 .
```

### Type Checking
```bash
mypy src/
```

## License

MIT License - Feel free to use and modify as needed.

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review Ollama documentation at [ollama.ai](https://ollama.ai)
3. Open an issue in the repository
