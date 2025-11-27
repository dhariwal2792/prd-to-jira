# PRD to JIRA Converter - Full Stack Application

An AI-powered application that converts Product Requirements Documents (PRDs) into structured JIRA epics and stories using Large Language Models. Features a Flask backend API with multi-LLM support (Ollama & Google Gemini) and a modern Next.js frontend for interactive story management.

## 🎥 Demo

https://github.com/user-attachments/assets/demo-video.mov

<video width="100%" controls>
  <source src="Demo.mov" type="video/mp4">
  Your browser does not support the video tag.
</video>

> **Note**: If the video doesn't play above, you can [download the demo video](Demo.mov) or view it directly in the repository.

---

## 🎯 Overview

This project consists of two main components:

1. **Backend (Flask API)**: AI-powered PRD parsing and JIRA structure generation
2. **Frontend (Next.js)**: Interactive UI for uploading PRDs, viewing, and editing generated stories

### Key Features

- 🤖 **Multi-LLM Support**: Use Ollama (local/privacy-focused) or Google Gemini (cloud/powerful)
- 📄 **Multiple Document Formats**: Support for TXT, Markdown, PDF, and DOCX files
- 🎯 **Intelligent Parsing**: Automatically extracts epics, stories, and acceptance criteria
- ✨ **Iterative Enhancement**: Refine stories with LangGraph-powered agents
- 📊 **Multiple Export Formats**: JSON and CSV for direct JIRA import
- 💾 **Session Management**: Track and manage multiple conversion sessions
- 🔄 **Story Actions**: Refine, split, map dependencies, enhance acceptance criteria
- 🎨 **Modern UI**: Built with Next.js 16, React 19, Tailwind CSS, and Framer Motion
- 🐳 **Docker Support**: Easy deployment with Docker Compose

---

## 📁 Project Structure

```
p41-hack-team-5/
├── backend/              # Flask API (Python)
│   ├── app.py           # Main Flask application
│   ├── src/             # Source code
│   ├── tests/           # Test suite (90.77% coverage)
│   ├── requirements.txt # Python dependencies
│   ├── Dockerfile       # Backend Docker configuration
│   └── .env             # Backend environment variables
├── ui/                  # Next.js Frontend (TypeScript)
│   ├── app/            # Next.js app directory
│   ├── components/     # React components
│   ├── hooks/          # Custom React hooks
│   ├── lib/            # Utility libraries
│   ├── package.json    # Node.js dependencies
│   ├── Dockerfile      # Frontend Docker configuration
│   └── .env            # Frontend environment variables
├── docker-compose.yml  # Docker orchestration
└── README.md          # This file
```

---

## 🚀 Quick Start with Docker

The easiest way to run both services is using Docker Compose:

### Prerequisites

- Docker and Docker Compose installed
- For Ollama: Install [Ollama](https://ollama.ai/download) locally
- For Gemini: Get API key from [Google AI Studio](https://makersuite.google.com/app/apikey)

### Step 1: Configure Environment Variables

**Backend** (`backend/.env`):
```bash
# LLM Provider Configuration
LLM_PROVIDER=gemini                    # or "ollama"
LLM_TEMPERATURE=0.7
LLM_MAX_TOKENS=4096

# Ollama Configuration (if using)
OLLAMA_HOST=http://host.docker.internal:11434
OLLAMA_MODEL=qwen3:8b

# Gemini Configuration (if using)
GEMINI_MODEL=gemini-1.5-flash
GOOGLE_API_KEY=your_api_key_here

# Flask Configuration
FLASK_ENV=development
FLASK_DEBUG=True
```

**Frontend** (`ui/.env`):
```bash
# API Configuration
NEXT_PUBLIC_API_HOST=http://localhost:5001
NEXT_PUBLIC_API_CONVERT_ENDPOINT=/api/convert
NEXT_PUBLIC_API_URL=http://localhost:5001/api/convert

# JIRA Configuration
NEXT_PUBLIC_JIRA_BASE_URL=https://your-domain.atlassian.net
NEXT_PUBLIC_JIRA_PROJECT_KEY=YOUR_KEY
JIRA_USER_EMAIL=your-email@example.com
JIRA_API_TOKEN=your_jira_api_token
```

### Step 2: Start Services

```bash
# Start both services
docker-compose up

# Or run in detached mode
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Step 3: Access Application

- **Frontend UI**: http://localhost:3000
- **Backend API**: http://localhost:5001
- **API Documentation**: http://localhost:5001
- **Health Check**: http://localhost:5001/health

---

## 💻 Local Development Setup

If you prefer to run services locally without Docker:

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure .env file (see backend/.env.example)

# Start Flask server
python app.py
```

Backend will run on http://localhost:5001

### Frontend Setup

```bash
cd ui

# Install dependencies
npm install

# Configure .env file

# Start development server
npm run dev
```

Frontend will run on http://localhost:3000

---

## 🔧 Backend Details

### Technology Stack

- **Framework**: Flask 3.0+
- **LLM Integration**:
  - LangChain 0.3+
  - LangGraph 0.2+ (stateful agents)
  - LangChain-Ollama 0.2+
  - LangChain-Google-GenAI 3.2+
- **Document Processing**:
  - PyPDF 3.17+ (PDF)
  - python-docx 1.1+ (DOCX)
- **Testing**: pytest with 90.77% code coverage

### API Endpoints

#### Core Endpoints
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/api/check-ollama` | GET | Check Ollama connection |
| `/api/convert` | POST | Convert PRD to JIRA JSON |
| `/api/convert-csv` | POST | Convert PRD to JIRA CSV |

#### Story Enhancement
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/story/enhance` | POST | Enhance story (iterative) |
| `/api/story/accept` | POST | Accept and persist enhancements |

#### Session Management
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/sessions` | GET | List all sessions |
| `/api/sessions/<id>` | GET | Get session details |
| `/api/sessions/<id>` | DELETE | Delete session |

### Supported Document Formats

- Text (`.txt`)
- Markdown (`.md`, `.markdown`)
- PDF (`.pdf`)
- Word (`.docx`)

**File Size Limit**: 16MB

### LLM Providers

#### Option A: Ollama (Local)

```bash
# Install Ollama
brew install ollama  # macOS
# Or visit: https://ollama.ai/download

# Start Ollama server
ollama serve

# Pull model
ollama pull qwen3:8b

# Configure backend/.env
LLM_PROVIDER=ollama
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=qwen3:8b
```

**Pros**: Free, private, offline capability
**Best for**: Development, privacy-sensitive work

#### Option B: Google Gemini (Cloud)

```bash
# Get API key from: https://makersuite.google.com/app/apikey

# Configure backend/.env
LLM_PROVIDER=gemini
GEMINI_MODEL=gemini-1.5-flash
GOOGLE_API_KEY=your_api_key_here
```

**Pros**: Powerful, fast, large context window
**Best for**: Production, high-volume processing

### Usage Examples

#### Convert PRD to JIRA

```bash
curl -X POST http://localhost:5001/api/convert \
  -F "file=@path/to/prd.md"
```

#### Enhance a Story

```bash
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

### Running Tests

```bash
cd backend
source venv/bin/activate

# Run all tests
pytest -v

# Run with coverage
pytest --cov=src --cov=app --cov-report=html

# View coverage report
open htmlcov/index.html
```

For detailed backend documentation, see [backend/README.md](backend/README.md)

---

## 🎨 Frontend Details

### Technology Stack

- **Framework**: Next.js 16 with App Router
- **React**: Version 19.2.0
- **Styling**:
  - Tailwind CSS 3.4+
  - Radix UI components
  - Framer Motion for animations
- **UI Components**:
  - Custom components with shadcn/ui
  - Drag & Drop with @dnd-kit
  - Toast notifications
  - Dark mode support
- **TypeScript**: Full type safety

### Features

- 📤 **Drag & Drop Upload**: Easy PRD file upload
- 📊 **Interactive Dashboard**: View and manage epics and stories
- ✏️ **Inline Editing**: Edit stories and acceptance criteria
- 🤖 **AI Refinement**: Use AI to enhance stories
- 🎯 **JIRA Integration**: Push stories directly to JIRA
- 🌓 **Dark Mode**: Built-in theme switching
- ✨ **Smooth Animations**: Polished UI with Framer Motion
- 📱 **Responsive Design**: Works on all screen sizes

### Key Pages

- `/` - Home page with PRD upload
- `/workspace` - Main workspace for editing stories
- `/success` - Success confirmation after JIRA push

### Development

```bash
cd ui

# Install dependencies
npm install

# Start dev server
npm run dev

# Build for production
npm run build

# Start production server
npm start

# Run linter
npm run lint
```

### Environment Variables

The frontend requires these environment variables in `ui/.env`:

```bash
# API endpoints
NEXT_PUBLIC_API_HOST=http://localhost:5001
NEXT_PUBLIC_API_CONVERT_ENDPOINT=/api/convert
NEXT_PUBLIC_API_URL=http://localhost:5001/api/convert

# JIRA configuration
NEXT_PUBLIC_JIRA_BASE_URL=https://your-domain.atlassian.net
NEXT_PUBLIC_JIRA_PROJECT_KEY=YOUR_KEY
JIRA_USER_EMAIL=your-email@example.com
JIRA_API_TOKEN=your_jira_api_token
```

---

## 🐳 Docker Configuration

### Services

#### Backend Service
- **Port**: 5001
- **Image**: Python 3.11-slim
- **Features**:
  - Hot reload with volume mounting
  - Health check endpoint
  - Auto-restart on failure
  - Environment variables from `backend/.env`

#### Frontend Service
- **Port**: 3000
- **Image**: Node.js 20-alpine
- **Features**:
  - Hot reload with volume mounting
  - Depends on backend service
  - Auto-restart on failure
  - Environment variables from `ui/.env`

### Docker Commands

```bash
# Build and start
docker-compose up --build

# Start in background
docker-compose up -d

# View logs
docker-compose logs -f backend
docker-compose logs -f frontend

# Stop services
docker-compose down

# Remove volumes
docker-compose down -v

# Rebuild specific service
docker-compose build backend
docker-compose up backend
```

---

## 🔄 Workflow

1. **Upload PRD**: Use the frontend UI to upload your PRD document
2. **AI Processing**: Backend parses and generates JIRA structure
3. **Review & Edit**: View generated epics and stories in the workspace
4. **AI Enhancement**: Use AI to refine, split, or enhance stories
5. **Push to JIRA**: Export to CSV or push directly to JIRA

---

## 🛠️ Troubleshooting

### Backend Issues

**Port 5001 already in use:**
```bash
lsof -i :5001
kill -9 <PID>
```

**Ollama connection error:**
```bash
# Start Ollama
ollama serve

# Verify it's running
curl http://localhost:11434/api/tags
```

**Module not found:**
```bash
cd backend
source venv/bin/activate
pip install -r requirements.txt
```

### Frontend Issues

**Port 3000 already in use:**
```bash
lsof -i :3000
kill -9 <PID>
```

**Dependencies issue:**
```bash
cd ui
rm -rf node_modules package-lock.json
npm install
```

### Docker Issues

**Containers not starting:**
```bash
docker-compose down
docker-compose up --build
```

**View container logs:**
```bash
docker-compose logs backend
docker-compose logs frontend
```

**Clean up everything:**
```bash
docker-compose down -v
docker system prune -a
```

---

## 📚 Additional Documentation

- **[backend/README.md](backend/README.md)** - Detailed backend documentation
- **[backend/ARCHITECTURE.md](backend/ARCHITECTURE.md)** - System architecture
- **[backend/TEST_COVERAGE_REPORT.md](backend/TEST_COVERAGE_REPORT.md)** - Test coverage details
- **[JIRA_INTEGRATION.md](ui/JIRA_INTEGRATION.md)** - JIRA integration guide
- **[ENV_SETUP.md](ui/ENV_SETUP.md)** - Environment setup guide

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Guidelines

- Backend: Write tests for new features (maintain >90% coverage)
- Frontend: Follow TypeScript best practices
- Use conventional commit messages
- Update documentation for API changes

---

## 📝 License

[Your License Here]

---

## 🙏 Acknowledgments

Built with:
- [Flask](https://flask.palletsprojects.com/) - Backend framework
- [Next.js](https://nextjs.org/) - Frontend framework
- [LangChain](https://python.langchain.com/) - LLM orchestration
- [LangGraph](https://langchain-ai.github.io/langgraph/) - Stateful agents
- [Ollama](https://ollama.ai/) - Local LLM runtime
- [Google Gemini](https://ai.google.dev/) - Cloud AI platform
- [Tailwind CSS](https://tailwindcss.com/) - Styling
- [Radix UI](https://www.radix-ui.com/) - UI components
- [Framer Motion](https://www.framer.com/motion/) - Animations

---

## 📧 Support

For issues and questions:
- Open an issue on GitHub
- Check the troubleshooting section above
- Review detailed documentation in respective folders

---

## 🗺️ Roadmap

- [x] Docker containerization
- [x] Multi-LLM support (Ollama & Gemini)
- [x] Interactive web UI
- [x] Session management
- [x] Story enhancement with LangGraph
- [ ] Direct JIRA API integration
- [ ] Real-time collaboration
- [ ] User authentication
- [ ] Persistent storage (PostgreSQL/Redis)
- [ ] Additional LLM providers (OpenAI, Claude)
- [ ] Batch processing API
- [ ] Mobile app

---

**Version**: 1.0.0
**Last Updated**: November 2025
