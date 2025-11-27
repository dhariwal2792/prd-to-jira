# PRD to JIRA Converter - System Architecture

## Overview

The PRD to JIRA Converter is a Flask-based application that uses Large Language Models (LLMs) to automatically convert Product Requirements Documents into structured JIRA epics and stories, with iterative enhancement capabilities powered by LangGraph.

## Architecture Diagram

See `architecture-diagram.drawio` - Import this file into [Draw.io](https://app.diagrams.net/) or [diagrams.net](https://www.diagrams.net/) to view and edit the architecture diagram.

### How to View the Diagram:
1. Go to https://app.diagrams.net/
2. Click "Open Existing Diagram"
3. Select the `architecture-diagram.drawio` file
4. The diagram will open with full interactivity

## System Architecture

### 1. Client Layer

**Components:**
- **Web UI / Frontend**: Browser-based interface for uploading PRDs and managing conversions
- **CLI / API Client**: Command-line tools or programmatic API clients

**Responsibilities:**
- File upload and management
- User interaction
- Result visualization
- API communication

---

### 2. API Gateway Layer (Flask Application)

**Main Component:** `app.py`

**REST API Endpoints:**

#### Core Endpoints:
- `GET /health` - Health check and status monitoring
- `POST /api/convert` - Convert PRD to JIRA JSON format
- `POST /api/convert-csv` - Convert PRD to JIRA CSV import format
- `GET /api/check-ollama` - Check Ollama server connection status

#### Story Enhancement Endpoints:
- `POST /api/story/enhance` - Iteratively enhance a specific story
- `POST /api/story/accept` - Accept and persist accumulated enhancements

#### Session Management Endpoints:
- `GET /api/sessions` - List all active sessions
- `GET /api/sessions/<id>` - Get specific session details
- `DELETE /api/sessions/<id>` - Delete a session

**Features:**
- CORS enabled for cross-origin requests
- Error handlers for 404, 413 (file too large)
- File upload validation (max 16MB)
- Supported formats: TXT, MD, Markdown, PDF, DOCX
- Request/response logging

---

### 3. Core Services Layer

#### 3.1 Document Processing

**PRD Parser** (`src/prd_parser.py`)
```
Responsibilities:
- Parse multiple document formats (TXT, MD, PDF, DOCX)
- Extract and clean content
- Extract metadata (title, version, author, date)
- Normalize whitespace and formatting
```

**Supported Formats:**
- **Text Files** (.txt, .md, .markdown): Direct text extraction
- **PDF Files** (.pdf): Uses pypdf library for text extraction
- **Word Documents** (.docx): Uses python-docx for paragraph and table extraction

#### 3.2 LLM Integration

**LLM Provider Factory** (`src/llm_provider.py`)
```python
Factory Pattern for Multiple LLM Providers:

├── Ollama Provider
│   ├── Model: ChatOllama (langchain-ollama)
│   ├── Default: qwen3:8b
│   └── Config: http://localhost:11434
│
└── Gemini Provider
    ├── Model: ChatGoogleGenerativeAI
    ├── Default: gemini-pro
    └── Auth: GOOGLE_API_KEY
```

**LLM Client** (`src/llm_client.py`)
```
Unified interface for:
- JIRA structure generation
- Prompt building and customization
- Response parsing (JSON extraction)
- Multi-provider support
- Temperature and token control
```

**Ollama Client** (`src/ollama_client.py`)
```
Legacy Ollama-specific client:
- Direct Ollama API integration
- Connection testing
- Model listing
- Request/response handling
```

#### 3.3 Story Enhancement Engine

**Story Enhancement Agent** (`src/story_agent.py`)

**Architecture:**
```
LangGraph Workflow:
    START
      ↓
    Router → [refine, split, dependencies, acceptance_criteria]
      ↓
   Actions:
   ├─ Refine Story: Improve title, description, criteria
   ├─ Split Story: Break into sub-stories
   ├─ Map Dependencies: Identify blockers and relationships
   └─ Enhance Criteria: Add Given-When-Then scenarios
      ↓
   MemorySaver (Checkpoint)
      ↓
     END
```

**Features:**
- **Stateful Workflow**: Uses LangGraph for state management
- **Memory Persistence**: MemorySaver stores conversation history
- **Iterative Enhancement**: Multiple enhancement rounds before commit
- **Context Awareness**: Uses PRD content and epic context
- **Multi-Action Support**:
  - `refine`: Improve story details with user feedback
  - `split`: Break large stories into manageable sub-stories
  - `dependencies`: Map relationships between stories
  - `acceptance_criteria`: Generate testable criteria with Given-When-Then format

#### 3.4 Output Formatting

**JIRA Formatter** (`src/jira_formatter.py`)
```
Responsibilities:
- Structure validation and normalization
- Priority normalization (High/Medium/Low)
- Type normalization (Story/Task/Bug)
- Story points validation (Fibonacci: 1,2,3,5,8,13,21)
- Label formatting (comma/semicolon separation)
- Metadata generation (epic/story counts, timestamps)
- Export formats:
  ├─ JSON: Structured data for APIs
  └─ CSV: JIRA import format with Epic Links
```

**Output Structure:**
```json
{
  "metadata": {
    "generated_at": "2024-01-01T00:00:00Z",
    "epic_count": 3,
    "story_count": 15,
    "version": "1.0"
  },
  "project_name": "Project Name",
  "project_key": "PROJ",
  "prd_content": "Original PRD text...",
  "epics": [
    {
      "title": "Epic Title",
      "description": "Epic description",
      "priority": "High",
      "labels": ["backend", "api"],
      "stories": [
        {
          "title": "As a user, I want...",
          "description": "Detailed description",
          "priority": "Medium",
          "type": "Story",
          "story_points": 5,
          "acceptance_criteria": [
            "Given... When... Then..."
          ],
          "labels": ["feature"]
        }
      ]
    }
  ]
}
```

#### 3.5 Session Management

**Session Manager** (`src/session_manager.py`)
```
In-Memory Session Store:
├── Session Data
│   ├── session_id (UUID)
│   ├── jira_data (full JIRA structure)
│   ├── created_at (timestamp)
│   ├── last_accessed (timestamp)
│   └── conversation_count (int)
│
└── Agent Instances
    └── StoryEnhancementAgent (per session)

Operations:
- create_session(jira_data) → session_id
- get_session(session_id) → session_data
- get_jira_data(session_id) → jira_data
- get_agent(session_id) → agent
- update_story(session_id, epic_idx, story_idx, story)
- delete_session(session_id)
- list_sessions() → session_list
```

**Features:**
- One agent instance per session for conversation continuity
- Automatic timestamp updates
- Conversation tracking
- Story-level updates without full data replacement

#### 3.6 Configuration Management

**Config** (`src/config.py`)
```python
Dataclass-based configuration:

Environment Variables:
├── LLM_PROVIDER (ollama|gemini)
├── OLLAMA_HOST (default: http://localhost:11434)
├── OLLAMA_MODEL (default: qwen3:8b)
├── GEMINI_MODEL (default: gemini-pro)
├── GOOGLE_API_KEY (required for Gemini)
├── LLM_TEMPERATURE (default: 0.7)
└── LLM_MAX_TOKENS (default: 4096)

Methods:
- load(config_path) → Config from JSON file
- save(config_path) → Serialize to JSON
- to_dict() → Dictionary representation
```

---

### 4. External Services Layer

#### 4.1 Ollama Server
```
Local LLM Server:
- URL: http://localhost:11434
- API: /api/generate, /api/tags
- Models: qwen3:8b, llama3, mistral, etc.
- Features: Local inference, privacy-preserving
```

#### 4.2 Google Gemini API
```
Cloud LLM Service:
- Authentication: GOOGLE_API_KEY
- Models: gemini-pro, gemini-1.5-pro, gemini-1.5-flash
- Features: High performance, large context windows
```

---

## Data Flow

### Flow 1: PRD Conversion
```
1. Client uploads PRD file
   ↓
2. Flask validates file (type, size)
   ↓
3. PRDParser extracts content
   ↓
4. LLMClient generates JIRA structure
   ├─ LLMProvider selects provider (Ollama/Gemini)
   ├─ Builds prompt with config options
   ├─ Invokes LLM
   └─ Parses JSON response
   ↓
5. JiraFormatter validates and formats
   ├─ Normalizes priorities and types
   ├─ Validates story points
   ├─ Adds metadata
   └─ Creates CSV if requested
   ↓
6. SessionManager creates session
   ├─ Generates UUID
   ├─ Stores JIRA data
   └─ Creates StoryEnhancementAgent
   ↓
7. Returns JSON/CSV + session_id
```

### Flow 2: Story Enhancement (Iterative)
```
1. Client requests enhancement
   {session_id, epic_index, story_index, action, message}
   ↓
2. SessionManager retrieves data
   ├─ Gets JIRA data
   ├─ Gets StoryEnhancementAgent
   └─ Extracts target story
   ↓
3. LangGraph processes enhancement
   ├─ Router determines action node
   ├─ Action node processes story
   │   ├─ Builds context-aware prompt
   │   ├─ Invokes LLM
   │   └─ Parses enhancement
   ├─ Updates current_story in state
   └─ MemorySaver persists checkpoint
   ↓
4. Returns enhancement result
   {
     "original_story": {...},      # From main JIRA data
     "previous_story": {...},      # Before this enhancement
     "enhancement": {...},         # Enhancement details
     "current_story": {...}        # Working version
   }
   ↓
5. Repeat steps 1-4 for multiple enhancements
   (All changes accumulate in LangGraph memory)
```

### Flow 3: Accept Enhancement
```
1. Client accepts enhancements
   {session_id, epic_index, story_index, current_story}
   ↓
2. SessionManager updates JIRA data
   ├─ Validates indices
   ├─ Replaces story in main data
   └─ Updates timestamp
   ↓
3. Returns success
   {
     "original_story": {...},   # Before acceptance
     "updated_story": {...}     # After acceptance
   }
   ↓
4. Future enhancements start from updated version
   (LangGraph memory can be cleared or continued)
```

---

## Key Design Patterns

### 1. Factory Pattern
**Location:** `src/llm_provider.py`
```python
# Abstracts LLM provider creation
llm = LLMProvider.create_llm(
    provider="ollama",  # or "gemini"
    model="qwen3:8b",
    temperature=0.7
)
```

### 2. Strategy Pattern
**Location:** `src/llm_client.py`
```python
# Different LLM strategies (Ollama, Gemini)
# Selected at runtime based on configuration
```

### 3. Builder Pattern
**Location:** Prompt building in `llm_client.py`, `ollama_client.py`, `story_agent.py`
```python
# Constructs complex prompts with optional components
prompt = self._build_prompt(
    prd_content=content,
    config=config
)
```

### 4. State Pattern
**Location:** `src/story_agent.py` (LangGraph)
```python
# Manages agent state transitions and memory
state = {
    "story": original,
    "current_story": working_version,
    "messages": conversation_history,
    ...
}
```

### 5. Repository Pattern
**Location:** `src/session_manager.py`
```python
# Abstracts data persistence (in-memory)
session_manager.create_session(data)
session_manager.get_jira_data(id)
session_manager.update_story(id, idx, story)
```

---

## Technology Stack

### Backend Framework
- **Flask** 3.0+: Lightweight web framework
- **Flask-CORS**: Cross-origin resource sharing

### LLM Integration
- **LangChain** 0.3+: LLM orchestration framework
- **LangChain-Ollama** 0.2+: Ollama provider
- **LangChain-Google-GenAI** 3.2+: Gemini provider
- **LangGraph** 0.2+: Stateful agent workflows with memory

### Document Processing
- **PyPDF** 3.17+: PDF text extraction
- **python-docx** 1.1+: DOCX document parsing

### Utilities
- **python-dotenv** 1.0+: Environment variable management
- **requests** 2.31+: HTTP client for Ollama

### Testing
- **pytest** 9.0+: Test framework
- **pytest-cov** 7.0+: Coverage reporting
- **pytest-mock** 3.15+: Mocking utilities
- **requests-mock** 1.12+: HTTP mocking

---

## Deployment Architecture

### Development
```
Local Environment:
├── Flask Dev Server (port 5001)
├── Ollama Server (port 11434)
└── File System Storage (temp files)
```

### Production Considerations

#### Scaling Options:
1. **Horizontal Scaling**
   - Load balancer → Multiple Flask instances
   - Shared Redis for session storage
   - Distributed LLM serving

2. **Vertical Scaling**
   - Increase worker processes (Gunicorn)
   - More memory for concurrent sessions
   - GPU for local LLM inference

#### Storage:
- **Current:** In-memory (volatile)
- **Recommended:** Redis/PostgreSQL for sessions
- **Files:** S3/Cloud Storage for uploaded PRDs

#### Security:
- **API Keys:** Environment variables, secrets manager
- **Authentication:** OAuth2, JWT tokens
- **Rate Limiting:** Per-user/IP limits
- **Input Validation:** File type, size, content sanitization

---

## Performance Characteristics

### Latency:
- **PRD Upload & Parse:** < 1 second
- **LLM Generation:** 10-60 seconds (depends on model, PRD size)
- **Story Enhancement:** 5-30 seconds per enhancement
- **CSV Export:** < 1 second

### Throughput:
- **Concurrent Users:** 10-50 (limited by LLM providers)
- **Session Storage:** Thousands (memory-limited)
- **File Size:** Max 16MB per upload

### Bottlenecks:
1. **LLM Inference**: Slowest operation
2. **Memory Usage**: Session and agent storage
3. **Ollama Availability**: Single point of failure for local LLM

---

## Monitoring & Observability

### Logging:
```python
# Flask built-in logging
app.logger.info("Request received")
app.logger.error("Error occurred", exc_info=True)
```

### Metrics to Track:
- Request count per endpoint
- Response times (p50, p95, p99)
- Error rates
- Active session count
- LLM API usage and costs
- File upload sizes

### Health Checks:
- `GET /health`: Application health
- `GET /api/check-ollama`: Ollama connectivity
- Session store availability
- LLM provider status

---

## Error Handling

### Client Errors (4xx):
- **400 Bad Request**: Invalid input, missing parameters
- **404 Not Found**: Session/resource not found
- **413 Payload Too Large**: File exceeds 16MB

### Server Errors (5xx):
- **500 Internal Server Error**: Unhandled exceptions
- **503 Service Unavailable**: LLM provider unavailable

### Error Response Format:
```json
{
  "error": "Error category",
  "message": "Detailed error message"
}
```

---

## Configuration

### Environment Variables:
```bash
# LLM Provider
LLM_PROVIDER=ollama              # ollama or gemini
LLM_TEMPERATURE=0.7              # 0.0 - 1.0
LLM_MAX_TOKENS=4096              # Max output tokens

# Ollama
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=qwen3:8b

# Gemini
GEMINI_MODEL=gemini-pro
GOOGLE_API_KEY=your_api_key_here

# Flask
FLASK_ENV=development
FLASK_DEBUG=True
```

### Runtime Configuration:
```python
# Can be overridden per request
{
  "model": "custom-model",
  "temperature": 0.5,
  "include_acceptance_criteria": true,
  "include_story_points": true
}
```

---

## Security Considerations

### Input Validation:
- File type whitelist (TXT, MD, PDF, DOCX)
- File size limit (16MB)
- Filename sanitization (werkzeug.utils.secure_filename)

### API Security:
- CORS configured for allowed origins
- No authentication (add JWT/OAuth for production)
- Rate limiting recommended

### Data Privacy:
- PRD content sent to LLM providers
- Session data stored in memory (volatile)
- No persistent storage of sensitive data

### LLM Safety:
- Prompt injection prevention (structured prompts)
- Output validation (JSON schema checking)
- Error message sanitization

---

## Testing Strategy

### Unit Tests (90.77% coverage):
- **Per Module Testing**: Each component tested independently
- **Mocking**: External services mocked (LLMs, file I/O)
- **Edge Cases**: Error conditions, invalid inputs
- **Fixtures**: Reusable test data and clients

### Integration Tests:
- API endpoint workflows
- LLM provider integration (optional, requires services)
- Session lifecycle testing

### Test Execution:
```bash
# Run all tests
pytest -v

# Run with coverage
pytest --cov=src --cov=app --cov-report=html

# Run specific module
pytest tests/test_llm_provider.py -v
```

---

## Future Enhancements

### Planned Features:
1. **Authentication & Authorization**
   - User accounts and API keys
   - Role-based access control

2. **Persistent Storage**
   - PostgreSQL for sessions
   - S3 for file storage
   - Redis for caching

3. **Async Processing**
   - Background task queue (Celery)
   - Webhooks for completion notifications
   - Progress tracking

4. **Enhanced LLM Features**
   - Model selection per request
   - Custom fine-tuned models
   - Prompt templates library

5. **UI/UX Improvements**
   - Web interface for story enhancement
   - Visual workflow editor
   - Export to multiple formats

6. **Analytics**
   - Usage metrics dashboard
   - Story quality scoring
   - LLM performance tracking

---

## Troubleshooting

### Common Issues:

#### 1. Ollama Connection Failed
```
Error: "Cannot connect to Ollama at http://localhost:11434"
Solution:
- Check Ollama is running: ollama serve
- Verify host configuration in .env
- Test connection: curl http://localhost:11434/api/tags
```

#### 2. Gemini API Key Invalid
```
Error: "GOOGLE_API_KEY environment variable is required"
Solution:
- Set GOOGLE_API_KEY in .env file
- Verify API key at https://makersuite.google.com/app/apikey
```

#### 3. File Upload Fails
```
Error: "Invalid file type" or "File too large"
Solution:
- Check file extension (must be .txt, .md, .pdf, .docx)
- Verify file size < 16MB
- Check file permissions
```

#### 4. Session Not Found
```
Error: "No session found with ID: xxx"
Solution:
- Sessions are in-memory and cleared on restart
- Verify session_id is correct
- Check session hasn't expired
```

---

## References

### Documentation:
- [Flask Documentation](https://flask.palletsprojects.com/)
- [LangChain Documentation](https://python.langchain.com/)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [Ollama Documentation](https://ollama.ai/docs)
- [Gemini API Documentation](https://ai.google.dev/docs)

### Source Code:
- Repository structure follows standard Python package layout
- All modules documented with docstrings
- Type hints used throughout
- See `TEST_COVERAGE_REPORT.md` for testing details

---

## Contributing

### Development Setup:
```bash
# Clone repository
git clone <repo-url>
cd prd-to-jira

# Create virtual environment
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows

# Install dependencies
pip install -r requirements.txt

# Run tests
pytest -v

# Start development server
python app.py
```

### Code Style:
- Follow PEP 8 guidelines
- Use type hints where applicable
- Write docstrings for all public functions
- Maintain test coverage above 90%

---

## License & Credits

This architecture documentation describes the PRD to JIRA Converter system.
For questions or contributions, please refer to the project repository.
