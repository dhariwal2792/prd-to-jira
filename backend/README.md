# PRD to JIRA Converter

Convert Product Requirements Documents (PRDs) into structured JIRA epics and stories using AI-powered Large Language Models (LLMs). Supports both local (Ollama) and cloud-based (Google Gemini) AI models with iterative story enhancement capabilities.

## Features

- 🤖 **Multi-LLM Support**: Use Ollama (local/privacy-focused) or Google Gemini (cloud/powerful)
- 📄 **Multiple Document Formats**: Support for TXT, Markdown, PDF, and DOCX files
- 🎯 **Intelligent Parsing**: Automatically extracts epics, stories, and acceptance criteria
- ✨ **Iterative Enhancement**: Refine stories with LangGraph-powered agents
- 📊 **Multiple Export Formats**: JSON and CSV for direct JIRA import
- 💾 **Session Management**: Track and manage multiple conversion sessions
- 🔄 **Story Actions**: Refine, split, map dependencies, enhance acceptance criteria
- 🧪 **Well-Tested**: 90.77% code coverage with comprehensive unit tests

## Architecture

See [ARCHITECTURE.md](ARCHITECTURE.md) for detailed system architecture and [architecture-diagram.drawio](architecture-diagram.drawio) for visual diagram.

## Quick Start

### Prerequisites

- Python 3.11 or higher
- **Choose one LLM provider:**
  - **Option A:** Ollama (local, free, privacy-focused) - Recommended for getting started
  - **Option B:** Google Gemini (cloud, powerful) - Requires API key

---

## Local Setup

### Step 1: Clone Repository

```bash
git clone <repository-url>
cd prd-to-jira
```

### Step 2: Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Choose and Configure LLM Provider

You can use **either Ollama or Gemini** (or switch between them).

---

## Option A: Setup with Ollama (Local, Recommended)

Ollama runs AI models locally on your machine - perfect for privacy and offline use.

### 1. Install Ollama

**macOS:**
```bash
# Download from website
# Visit: https://ollama.ai/download
# Or use Homebrew:
brew install ollama
```

**Linux:**
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

**Windows:**
```bash
# Download installer from: https://ollama.ai/download
```

### 2. Start Ollama Server

```bash
# Start Ollama service
ollama serve
```

This will start the Ollama server on `http://localhost:11434`

### 3. Pull AI Models

```bash
# Download recommended model (8B parameters, good balance)
ollama pull qwen3:8b

# Or try other models:
ollama pull llama3:8b      # Meta's Llama 3
ollama pull mistral:7b     # Mistral AI
ollama pull codellama:13b  # Code-focused model

# List available models
ollama list
```

**Model Recommendations:**
- `qwen3:8b` - Default, good all-around performance (4.7GB)
- `llama3:8b` - Excellent quality, slightly larger (4.7GB)
- `mistral:7b` - Fast and efficient (4.1GB)
- `codellama:13b` - Best for technical PRDs (7.4GB)

### 4. Verify Ollama Installation

```bash
# Test connection
curl http://localhost:11434/api/tags

# Or use the API endpoint
curl -X POST http://localhost:5001/api/check-ollama
```

### 5. Configure Environment for Ollama

Create a `.env` file in the project root:

```bash
# .env file for Ollama
LLM_PROVIDER=ollama
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=qwen3:8b
LLM_TEMPERATURE=0.7
LLM_MAX_TOKENS=4096
```

### 6. Test Ollama Setup

```bash
# In one terminal, ensure Ollama is running:
ollama serve

# In another terminal, start the Flask app:
python app.py
```

Visit `http://localhost:5001/api/check-ollama` to verify connection.

---

## Option B: Setup with Google Gemini (Cloud)

Google Gemini provides powerful cloud-based AI with large context windows.

### 1. Get Google API Key

1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click **"Create API Key"**
4. Copy your API key (keep it secure!)

**Free Tier:**
- 60 requests per minute
- 1,500 requests per day
- No credit card required

### 2. Configure Environment for Gemini

Create a `.env` file in the project root:

```bash
# .env file for Gemini
LLM_PROVIDER=gemini
GEMINI_MODEL=gemini-1.5-flash
GOOGLE_API_KEY=your_api_key_here
LLM_TEMPERATURE=0.7
LLM_MAX_TOKENS=4096
```

**Available Gemini Models:**
- `gemini-1.5-flash` - Fastest, best for most use cases (Recommended)
- `gemini-1.5-pro` - Most capable, larger context (2M tokens)
- `gemini-pro` - Previous generation, still very capable

### 3. Verify Gemini Setup

```bash
# Start the Flask app
python app.py

# Test the health endpoint
curl http://localhost:5001/health
```

---

## Step 5: Start the Application

```bash
python app.py
```

The API will be available at `http://localhost:5001`

### Verify Installation

```bash
# Check health
curl http://localhost:5001/health

# Check LLM connection (Ollama only)
curl http://localhost:5001/api/check-ollama
```

---

## Switching Between Ollama and Gemini

You can easily switch between providers by changing the `.env` file:

### Switch to Ollama:
```bash
LLM_PROVIDER=ollama
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=qwen3:8b
# Comment out: GOOGLE_API_KEY=...
```

### Switch to Gemini:
```bash
LLM_PROVIDER=gemini
GEMINI_MODEL=gemini-1.5-flash
GOOGLE_API_KEY=your_api_key_here
# Comment out: OLLAMA_HOST=...
```

**Restart the application** after changing the provider.

---

## Usage Examples

### 1. Convert PRD to JIRA (Basic)

```bash
curl -X POST http://localhost:5001/api/convert \
  -F "file=@path/to/your/prd.md"
```

### 2. Convert with Custom Model

**With Ollama:**
```bash
curl -X POST http://localhost:5001/api/convert \
  -F "file=@prd.md" \
  -F "model=llama3:8b" \
  -F "temperature=0.5"
```

**With Gemini:**
```bash
# Set LLM_PROVIDER=gemini in .env first
curl -X POST http://localhost:5001/api/convert \
  -F "file=@prd.md" \
  -F "model=gemini-1.5-pro"
```

### 3. Export to CSV

```bash
curl -X POST http://localhost:5001/api/convert-csv \
  -F "file=@prd.md" \
  -o jira_import.csv
```

### 4. Enhance a Story

```bash
# First, convert a PRD to get a session_id
curl -X POST http://localhost:5001/api/convert \
  -F "file=@prd.md"
# Returns: {"session_id": "abc-123", ...}

# Then enhance a specific story
curl -X POST http://localhost:5001/api/story/enhance \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "abc-123",
    "epic_index": 0,
    "story_index": 0,
    "action": "refine",
    "message": "Add more technical details"
  }'
```

### 5. Accept Enhancement

```bash
curl -X POST http://localhost:5001/api/story/accept \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "abc-123",
    "epic_index": 0,
    "story_index": 0,
    "current_story": {...}
  }'
```

---

## API Endpoints

### Core Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/api/check-ollama` | GET | Check Ollama connection (Ollama only) |
| `/api/convert` | POST | Convert PRD to JIRA JSON |
| `/api/convert-csv` | POST | Convert PRD to JIRA CSV |

### Story Enhancement Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/story/enhance` | POST | Enhance story (iterative) |
| `/api/story/accept` | POST | Accept and persist enhancements |

### Session Management

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/sessions` | GET | List all sessions |
| `/api/sessions/<id>` | GET | Get session details |
| `/api/sessions/<id>` | DELETE | Delete session |

---

## Configuration Options

### Environment Variables

```bash
# LLM Provider Selection
LLM_PROVIDER=ollama              # or "gemini"
LLM_TEMPERATURE=0.7              # 0.0-1.0 (creativity)
LLM_MAX_TOKENS=4096              # Max output length

# Ollama Configuration
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=qwen3:8b

# Gemini Configuration
GEMINI_MODEL=gemini-1.5-flash
GOOGLE_API_KEY=your_api_key_here
```

### Request Parameters

```json
{
  "model": "qwen3:8b",                    // Override default model
  "temperature": 0.7,                     // Control randomness
  "include_acceptance_criteria": true,    // Generate ACs
  "include_story_points": true            // Estimate points
}
```

---

## Supported Document Formats

| Format | Extension | Library Used |
|--------|-----------|--------------|
| Text | `.txt` | Built-in |
| Markdown | `.md`, `.markdown` | Built-in |
| PDF | `.pdf` | pypdf |
| Word | `.docx` | python-docx |

**File Size Limit:** 16MB

---

## Development

### Run Tests

```bash
# Activate virtual environment
source venv/bin/activate

# Run all tests
pytest -v

# Run with coverage
pytest --cov=src --cov=app --cov-report=html

# View coverage report
open htmlcov/index.html
```

**Test Coverage:** 90.77% (176 tests passed)

See [TEST_COVERAGE_REPORT.md](TEST_COVERAGE_REPORT.md) for details.

### Project Structure

```
prd-to-jira/
├── app.py                      # Flask application
├── src/
│   ├── config.py              # Configuration management
│   ├── prd_parser.py          # Document parsing
│   ├── llm_provider.py        # LLM provider factory
│   ├── llm_client.py          # Unified LLM client
│   ├── ollama_client.py       # Ollama-specific client
│   ├── jira_formatter.py      # JIRA output formatting
│   ├── session_manager.py     # Session management
│   └── story_agent.py         # LangGraph enhancement agent
├── tests/                      # Comprehensive test suite
├── .env                        # Environment configuration
├── requirements.txt            # Python dependencies
├── pytest.ini                  # Test configuration
├── ARCHITECTURE.md             # Architecture documentation
└── architecture-diagram.drawio # Visual architecture diagram
```

---

## Troubleshooting

### Ollama Issues

**Problem:** "Cannot connect to Ollama"
```bash
# Solution 1: Start Ollama
ollama serve

# Solution 2: Check if port is in use
lsof -i :11434

# Solution 3: Verify Ollama is installed
ollama --version

# Solution 4: Pull model if not available
ollama pull qwen3:8b
```

**Problem:** Model not found
```bash
# List available models
ollama list

# Pull the required model
ollama pull qwen3:8b
```

### Gemini Issues

**Problem:** "GOOGLE_API_KEY environment variable is required"
```bash
# Solution: Check .env file
cat .env | grep GOOGLE_API_KEY

# Or export directly
export GOOGLE_API_KEY=your_api_key_here
```

**Problem:** API quota exceeded
```
Error: "429 Too Many Requests"

Solution:
- Wait for rate limit to reset (1 minute)
- Check quotas at: https://makersuite.google.com/app/apikey
- Free tier: 60 requests/min, 1,500/day
```

### General Issues

**Problem:** Module not found errors
```bash
# Ensure virtual environment is activated
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

**Problem:** File upload fails
```bash
# Check file size (<16MB)
ls -lh your-file.pdf

# Verify file extension
# Supported: .txt, .md, .markdown, .pdf, .docx
```

**Problem:** Port 5001 already in use
```bash
# Find process using port
lsof -i :5001

# Kill the process
kill -9 <PID>

# Or change port in app.py
app.run(debug=True, host='0.0.0.0', port=5002)
```

---

## Performance Tips

### For Ollama:

1. **Use appropriate model size:**
   - 7-8B models: Fast, good quality (Recommended)
   - 13B models: Better quality, slower
   - Larger models: Best quality, requires more RAM/VRAM

2. **Hardware requirements:**
   - **Minimum:** 8GB RAM, 8GB disk space
   - **Recommended:** 16GB RAM, GPU with 6GB+ VRAM
   - **Optimal:** 32GB RAM, GPU with 12GB+ VRAM

3. **Enable GPU acceleration:**
   ```bash
   # Ollama automatically uses GPU if available
   # Check GPU usage:
   nvidia-smi  # For NVIDIA GPUs
   ```

### For Gemini:

1. **Model selection:**
   - `gemini-1.5-flash`: Fastest, best for most use cases
   - `gemini-1.5-pro`: Best quality, use for complex PRDs

2. **Rate limiting:**
   - Free tier: 60 requests/minute
   - Add delays for bulk processing
   - Consider paid tier for production

3. **Context optimization:**
   - Gemini supports 2M token context
   - Can handle very large PRDs in single request

---

## Cost Comparison

### Ollama (Local)
- **Cost:** FREE (after initial setup)
- **Privacy:** Complete - data stays local
- **Speed:** Depends on hardware (5-30 sec/request)
- **Offline:** Works without internet
- **Best for:** Development, privacy-sensitive work

### Google Gemini (Cloud)
- **Cost:**
  - Free tier: 1,500 requests/day
  - Paid: $0.00025/1K characters (input)
  - Paid: $0.0005/1K characters (output)
- **Privacy:** Data sent to Google
- **Speed:** Fast (3-10 sec/request)
- **Offline:** Requires internet
- **Best for:** Production, high-volume processing

---

## Examples

### Sample PRD

Create a file `sample_prd.md`:

```markdown
# E-Commerce Platform PRD

## Overview
Build a modern e-commerce platform for selling products online.

## Features

### User Management
- User registration and login
- Profile management
- Password reset functionality

### Product Catalog
- Browse products by category
- Search functionality
- Product detail pages
- Reviews and ratings

### Shopping Cart
- Add/remove items
- Update quantities
- Save cart for later

### Checkout
- Multiple payment methods
- Shipping address management
- Order confirmation
```

### Convert Sample PRD

```bash
# With Ollama
curl -X POST http://localhost:5001/api/convert \
  -F "file=@sample_prd.md" \
  > output.json

# View results
cat output.json | jq .

# Export to CSV
curl -X POST http://localhost:5001/api/convert-csv \
  -F "file=@sample_prd.md" \
  -o jira_import.csv
```

---

## Advanced Usage

### Custom Prompt Template

Create a config file `config.json`:

```json
{
  "llm_provider": "ollama",
  "ollama_model": "qwen3:8b",
  "temperature": 0.5,
  "custom_prompt": "Analyze this PRD and create JIRA stories: {prd_content}"
}
```

### Batch Processing

```python
import requests
import os

prd_files = ['prd1.md', 'prd2.md', 'prd3.md']

for prd_file in prd_files:
    with open(prd_file, 'rb') as f:
        response = requests.post(
            'http://localhost:5001/api/convert',
            files={'file': f}
        )

        if response.status_code == 200:
            result = response.json()
            session_id = result['session_id']
            print(f"Converted {prd_file}: {session_id}")
        else:
            print(f"Failed {prd_file}: {response.text}")
```

---

## Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

### Development Setup

```bash
# Install development dependencies
pip install -r requirements.txt

# Run tests before committing
pytest -v

# Check code coverage
pytest --cov=src --cov=app --cov-fail-under=90
```

---

## Documentation

- **[ARCHITECTURE.md](ARCHITECTURE.md)** - System architecture and design
- **[TEST_COVERAGE_REPORT.md](TEST_COVERAGE_REPORT.md)** - Testing documentation
- **[tests/README.md](tests/README.md)** - Test suite guide
- **[architecture-diagram.drawio](architecture-diagram.drawio)** - Visual architecture

---

## Technology Stack

- **Backend:** Flask 3.0+
- **LLM Integration:**
  - LangChain 0.3+
  - LangGraph 0.2+ (stateful agents)
  - LangChain-Ollama 0.2+
  - LangChain-Google-GenAI 3.2+
- **Document Processing:**
  - PyPDF 3.17+ (PDF)
  - python-docx 1.1+ (DOCX)
- **Testing:**
  - pytest 9.0+
  - pytest-cov 7.0+
  - 90.77% code coverage

---

## License

[Your License Here]

---

## Support

For issues and questions:
- Open an issue on GitHub
- Check [Troubleshooting](#troubleshooting) section
- Review [ARCHITECTURE.md](ARCHITECTURE.md) for system details

---

## Roadmap

- [ ] Web UI for file upload and visualization
- [ ] Real-time progress tracking
- [ ] Additional LLM providers (OpenAI, Claude)
- [ ] Persistent storage (PostgreSQL, Redis)
- [ ] User authentication and API keys
- [ ] Batch processing API
- [ ] Docker containerization
- [ ] JIRA direct integration

---

## Acknowledgments

Built with:
- [Flask](https://flask.palletsprojects.com/)
- [LangChain](https://python.langchain.com/)
- [LangGraph](https://langchain-ai.github.io/langgraph/)
- [Ollama](https://ollama.ai/)
- [Google Gemini](https://ai.google.dev/)
