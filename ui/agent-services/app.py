#!/usr/bin/env python3
"""
Flask API for PRD to JIRA Converter
Provides REST API endpoints for converting PRD documents to JIRA structure.
"""

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
import os
import tempfile
import json
from pathlib import Path
from datetime import datetime

from src.prd_parser import PRDParser
from src.ollama_client import OllamaClient
from src.llm_client import LLMClient
from src.jira_formatter import JiraFormatter
from src.config import Config
from src.story_agent import StoryEnhancementAgent
from src.session_manager import session_manager

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Configuration
UPLOAD_FOLDER = tempfile.gettempdir()
ALLOWED_EXTENSIONS = {'txt', 'md', 'markdown', 'pdf', 'docx'}
MAX_FILE_SIZE = 16 * 1024 * 1024  # 16MB

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE


def allowed_file(filename):
    """Check if file extension is allowed."""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat() + 'Z',
        'version': '1.0'
    })


@app.route('/api/check-ollama', methods=['GET'])
def check_ollama():
    """Check Ollama connection status."""
    try:
        config = Config()
        ollama_client = OllamaClient(
            host=config.ollama_host,
            model=config.ollama_model
        )

        is_connected = ollama_client.test_connection()
        available_models = ollama_client.list_models() if is_connected else []

        return jsonify({
            'status': 'connected' if is_connected else 'disconnected',
            'host': config.ollama_host,
            'default_model': config.ollama_model,
            'available_models': available_models
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 500


@app.route('/api/convert', methods=['POST'])
def convert_prd():
    """
    Convert PRD document to JIRA structure.

    Expected form data:
    - file: PRD document (required)
    - model: Ollama model to use (optional, default: qwen3:8b)
    - include_acceptance_criteria: boolean (optional, default: true)
    - include_story_points: boolean (optional, default: true)
    - temperature: float (optional, default: 0.7)

    Returns:
    - JSON with JIRA structure
    """
    # Check if file is present
    if 'file' not in request.files:
        return jsonify({
            'error': 'No file provided',
            'message': 'Please upload a PRD document'
        }), 400

    file = request.files['file']

    # Check if file is selected
    if file.filename == '':
        return jsonify({
            'error': 'No file selected',
            'message': 'Please select a file to upload'
        }), 400

    # Check file extension
    if not allowed_file(file.filename):
        return jsonify({
            'error': 'Invalid file type',
            'message': f'Allowed types: {", ".join(ALLOWED_EXTENSIONS)}'
        }), 400

    try:
        # Save uploaded file temporarily
        filename = secure_filename(file.filename)
        temp_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(temp_path)

        # Get optional parameters
        model = request.form.get('model', 'qwen3:8b')
        include_acceptance_criteria = request.form.get(
            'include_acceptance_criteria', 'true'
        ).lower() == 'true'
        include_story_points = request.form.get(
            'include_story_points', 'true'
        ).lower() == 'true'
        temperature = float(request.form.get('temperature', '0.7'))

        # Configure
        config = Config()
        config.ollama_model = model
        config.include_acceptance_criteria = include_acceptance_criteria
        config.include_story_points = include_story_points
        config.temperature = temperature

        # Parse PRD
        prd_parser = PRDParser()
        prd_content = prd_parser.parse(Path(temp_path))

        # Generate JIRA structure using configured LLM provider
        llm_client = LLMClient(config)
        jira_data = llm_client.generate_jira_structure(prd_content, config)

        # Format output with PRD content
        jira_formatter = JiraFormatter()
        formatted_output = jira_formatter.format(jira_data, prd_content=prd_content)

        # Create session and store JIRA data
        session_id = session_manager.create_session(formatted_output)

        # Clean up temp file
        os.remove(temp_path)

        return jsonify({
            'success': True,
            'session_id': session_id,
            'data': formatted_output
        })

    except FileNotFoundError as e:
        return jsonify({
            'error': 'File not found',
            'message': str(e)
        }), 404
    except ValueError as e:
        return jsonify({
            'error': 'Invalid input',
            'message': str(e)
        }), 400
    except Exception as e:
        # Clean up temp file if it exists
        if 'temp_path' in locals() and os.path.exists(temp_path):
            os.remove(temp_path)

        return jsonify({
            'error': 'Conversion failed',
            'message': str(e)
        }), 500


@app.route('/api/convert-csv', methods=['POST'])
def convert_prd_to_csv():
    """
    Convert PRD document to JIRA CSV import format.

    Expected form data:
    - file: PRD document (required)
    - model: Ollama model to use (optional)

    Returns:
    - CSV file for JIRA import
    """
    # Similar to /api/convert but returns CSV
    if 'file' not in request.files:
        return jsonify({
            'error': 'No file provided'
        }), 400

    file = request.files['file']

    if file.filename == '' or not allowed_file(file.filename):
        return jsonify({
            'error': 'Invalid file'
        }), 400

    try:
        # Save and process file
        filename = secure_filename(file.filename)
        temp_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(temp_path)

        model = request.form.get('model', 'qwen3:8b')
        config = Config()
        # Override model if provided (works for both Ollama and Gemini)
        if config.llm_provider == "ollama":
            config.ollama_model = model
        elif config.llm_provider == "gemini":
            config.gemini_model = model

        # Parse and convert
        prd_parser = PRDParser()
        prd_content = prd_parser.parse(Path(temp_path))

        llm_client = LLMClient(config)
        jira_data = llm_client.generate_jira_structure(prd_content, config)

        jira_formatter = JiraFormatter()
        formatted_output = jira_formatter.format(jira_data, prd_content=prd_content)

        # Export to CSV
        csv_path = os.path.join(app.config['UPLOAD_FOLDER'], 'jira_import.csv')
        jira_formatter.export_to_csv(formatted_output, csv_path)

        # Clean up temp PRD file
        os.remove(temp_path)

        # Send CSV file
        return send_file(
            csv_path,
            mimetype='text/csv',
            as_attachment=True,
            download_name='jira_import.csv'
        )

    except Exception as e:
        if 'temp_path' in locals() and os.path.exists(temp_path):
            os.remove(temp_path)

        return jsonify({
            'error': 'Conversion failed',
            'message': str(e)
        }), 500


@app.route('/api/story/enhance', methods=['POST'])
def enhance_story():
    """
    Enhance a specific story using LangGraph agent with session memory.

    Expected JSON payload:
    {
        "session_id": "uuid-from-convert-endpoint",
        "epic_index": 0,
        "story_index": 2,
        "action": "refine|split|dependencies|acceptance_criteria",
        "message": "Optional user message for refinement"
    }

    Returns:
    - JSON with enhancement results
    """
    try:
        data = request.get_json()

        if not data:
            return jsonify({
                'error': 'No data provided',
                'message': 'Please provide JSON payload'
            }), 400

        # Validate required fields
        required_fields = ['session_id', 'epic_index', 'story_index', 'action']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'error': f'Missing required field: {field}',
                    'message': f'Please provide {field}'
                }), 400

        session_id = data['session_id']
        epic_index = data['epic_index']
        story_index = data['story_index']
        action = data['action']
        user_message = data.get('message')

        # Get JIRA data from session
        jira_data = session_manager.get_jira_data(session_id)
        if not jira_data:
            return jsonify({
                'error': 'Session not found',
                'message': f'No session found with ID: {session_id}'
            }), 404

        # Validate action
        valid_actions = ['refine', 'split', 'dependencies', 'acceptance_criteria']
        if action not in valid_actions:
            return jsonify({
                'error': 'Invalid action',
                'message': f'Action must be one of: {", ".join(valid_actions)}'
            }), 400

        # Validate indices
        epics = jira_data.get('epics', [])
        if epic_index < 0 or epic_index >= len(epics):
            return jsonify({
                'error': 'Invalid epic_index',
                'message': f'Epic index must be between 0 and {len(epics) - 1}'
            }), 400

        epic = epics[epic_index]
        stories = epic.get('stories', [])

        if story_index < 0 or story_index >= len(stories):
            return jsonify({
                'error': 'Invalid story_index',
                'message': f'Story index must be between 0 and {len(stories) - 1}'
            }), 400

        story = stories[story_index]

        # Get agent from session (same instance across all enhancements)
        agent = session_manager.get_agent(session_id)
        if not agent:
            return jsonify({
                'error': 'Agent not found',
                'message': f'No agent found for session: {session_id}. Session may have expired.'
            }), 404

        # Get PRD content from jira_data
        prd_content = jira_data.get('prd_content')

        # Enhance story with PRD context and session memory
        # This returns both enhancement details and current working story
        result = agent.enhance_story(
            story=story,
            action=action,
            session_id=session_id,
            epic_context={
                'title': epic.get('title'),
                'description': epic.get('description')
            },
            all_stories=stories,
            prd_content=prd_content,
            user_message=user_message
        )

        # Update conversation count
        session_manager.update_conversation_count(session_id)

        # Extract data from result
        enhancement = result.get('enhancement', {})
        current_story = result.get('current_story', story)
        previous_story = result.get('previous_story', story)  # Previous state before this enhancement

        return jsonify({
            'success': True,
            'session_id': session_id,
            'action': action,
            'epic_index': epic_index,
            'story_index': story_index,
            'original_story': previous_story,  # Previous state (before this enhancement)
            'enhancement': enhancement,  # Enhancement details
            'current_story': current_story,  # Current working version after this enhancement
            'note': 'Main JIRA data not modified. Call /api/story/accept to persist changes.'
        })

    except Exception as e:
        return jsonify({
            'error': 'Enhancement failed',
            'message': str(e)
        }), 500


@app.route('/api/story/accept', methods=['POST'])
def accept_enhancement():
    """
    Accept accumulated enhancements and update the main JIRA data in the session.

    This endpoint applies all enhancements accumulated in LangGraph memory
    to the main jira_data and clears the working state.

    Expected JSON payload:
    {
        "session_id": "uuid-from-convert-endpoint",
        "epic_index": 0,
        "story_index": 2,
        "current_story": {
            // The current_story from /api/story/enhance response
        }
    }

    Returns:
    - JSON with success status and updated story
    """
    try:
        data = request.get_json()

        if not data:
            return jsonify({
                'error': 'No data provided',
                'message': 'Please provide JSON payload'
            }), 400

        # Validate required fields
        required_fields = ['session_id', 'epic_index', 'story_index', 'current_story']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'error': f'Missing required field: {field}',
                    'message': f'Please provide {field}'
                }), 400

        session_id = data['session_id']
        epic_index = data['epic_index']
        story_index = data['story_index']
        current_story = data['current_story']

        # Get JIRA data from session
        jira_data = session_manager.get_jira_data(session_id)
        if not jira_data:
            return jsonify({
                'error': 'Session not found',
                'message': f'No session found with ID: {session_id}'
            }), 404

        # Validate indices
        epics = jira_data.get('epics', [])
        if epic_index < 0 or epic_index >= len(epics):
            return jsonify({
                'error': 'Invalid epic_index',
                'message': f'Epic index must be between 0 and {len(epics) - 1}'
            }), 400

        epic = epics[epic_index]
        stories = epic.get('stories', [])

        if story_index < 0 or story_index >= len(stories):
            return jsonify({
                'error': 'Invalid story_index',
                'message': f'Story index must be between 0 and {len(stories) - 1}'
            }), 400

        original_story = stories[story_index]

        # Update the story in the session with the final working version
        success = session_manager.update_story(
            session_id=session_id,
            epic_index=epic_index,
            story_index=story_index,
            updated_story=current_story
        )

        if not success:
            return jsonify({
                'error': 'Update failed',
                'message': 'Failed to update story in session'
            }), 500

        return jsonify({
            'success': True,
            'message': 'Enhancements accepted and main JIRA data updated',
            'session_id': session_id,
            'epic_index': epic_index,
            'story_index': story_index,
            'original_story': original_story,
            'updated_story': current_story,
            'note': 'Future enhancements will start fresh from this updated version'
        })

    except Exception as e:
        return jsonify({
            'error': 'Accept failed',
            'message': str(e)
        }), 500


@app.route('/api/sessions', methods=['GET'])
def list_sessions():
    """List all active sessions."""
    sessions = session_manager.list_sessions()
    return jsonify({
        'success': True,
        'count': len(sessions),
        'sessions': sessions
    })


@app.route('/api/sessions/<session_id>', methods=['GET'])
def get_session(session_id):
    """Get session data by ID."""
    session_data = session_manager.get_session(session_id)

    if not session_data:
        return jsonify({
            'error': 'Session not found',
            'message': f'No session found with ID: {session_id}'
        }), 404

    return jsonify({
        'success': True,
        'session': session_data
    })


@app.route('/api/sessions/<session_id>', methods=['DELETE'])
def delete_session(session_id):
    """Delete a session."""
    deleted = session_manager.delete_session(session_id)

    if not deleted:
        return jsonify({
            'error': 'Session not found',
            'message': f'No session found with ID: {session_id}'
        }), 404

    return jsonify({
        'success': True,
        'message': 'Session deleted successfully'
    })


@app.route('/', methods=['GET'])
def index():
    """API documentation endpoint."""
    return jsonify({
        'name': 'PRD to JIRA Converter API with LangGraph Memory',
        'version': '3.1',
        'endpoints': {
            'GET /health': 'Health check',
            'GET /api/check-ollama': 'Check Ollama connection status',
            'POST /api/convert': 'Convert PRD to JIRA JSON (creates session)',
            'POST /api/convert-csv': 'Convert PRD to JIRA CSV',
            'POST /api/story/enhance': 'Enhance story with session memory',
            'POST /api/story/accept': 'Accept enhancement and update main JIRA data',
            'GET /api/sessions': 'List all sessions',
            'GET /api/sessions/<id>': 'Get session by ID',
            'DELETE /api/sessions/<id>': 'Delete session'
        },
        'supported_formats': list(ALLOWED_EXTENSIONS),
        'max_file_size': f'{MAX_FILE_SIZE // (1024 * 1024)}MB',
        'documentation': {
            'POST /api/convert': {
                'description': 'Upload PRD, get JIRA structure and session_id',
                'parameters': {
                    'file': 'PRD document (required)',
                    'model': 'Ollama model (optional, default: qwen3:8b)',
                    'include_acceptance_criteria': 'boolean (optional, default: true)',
                    'include_story_points': 'boolean (optional, default: true)',
                    'temperature': 'float (optional, default: 0.7)'
                },
                'returns': 'session_id and JIRA data',
                'example': 'curl -X POST -F "file=@prd.docx" http://localhost:5001/api/convert'
            },
            'POST /api/story/enhance': {
                'description': 'Iteratively enhance stories using LangGraph (accumulates changes in memory)',
                'actions': ['refine', 'split', 'dependencies', 'acceptance_criteria'],
                'parameters': {
                    'session_id': 'Session ID from /api/convert (required)',
                    'epic_index': 'Index of epic (required)',
                    'story_index': 'Index of story in epic (required)',
                    'action': 'Enhancement action (required)',
                    'message': 'User message for refinement (optional)'
                },
                'returns': {
                    'original_story': 'Story from main JIRA data (unchanged)',
                    'enhancement': 'Latest enhancement details',
                    'current_story': 'Working version with accumulated enhancements',
                    'note': 'Main JIRA data not modified until /api/story/accept is called'
                },
                'behavior': 'Each call builds on previous enhancements in LangGraph memory',
                'example': '''curl -X POST http://localhost:5001/api/story/enhance \\
  -H "Content-Type: application/json" \\
  -d '{"session_id": "uuid", "epic_index": 0, "story_index": 2, "action": "refine", "message": "Make it more detailed"}'
'''
            },
            'POST /api/story/accept': {
                'description': 'Accept all accumulated enhancements and persist to main JIRA data',
                'note': 'Call after multiple /api/story/enhance iterations to finalize changes',
                'parameters': {
                    'session_id': 'Session ID (required)',
                    'epic_index': 'Index of epic (required)',
                    'story_index': 'Index of story in epic (required)',
                    'current_story': 'The current_story from last /api/story/enhance response (required)'
                },
                'returns': 'Updated story (main JIRA data is now permanently modified)',
                'behavior': 'Replaces story in main JIRA data with the accumulated working version',
                'example': '''curl -X POST http://localhost:5001/api/story/accept \\
  -H "Content-Type: application/json" \\
  -d '{"session_id": "uuid", "epic_index": 0, "story_index": 2, "current_story": {...}}'
'''
            }
        },
        'workflow': {
            '1': 'Upload PRD → Get session_id and initial JIRA data',
            '2': 'Call /api/story/enhance #1 → Refine description (stored in LangGraph memory)',
            '3': 'Call /api/story/enhance #2 → Add dependencies (builds on refinement)',
            '4': 'Call /api/story/enhance #3 → Enhance acceptance criteria (builds on both)',
            '5': 'Call /api/story/accept → Apply all accumulated changes to main JIRA data',
            '6': 'Repeat for other stories or further enhance the same story',
            'key_feature': 'LangGraph tracks working story state across multiple enhancements before commit'
        }
    })


@app.errorhandler(413)
def file_too_large(e):
    """Handle file too large error."""
    return jsonify({
        'error': 'File too large',
        'message': f'Maximum file size is {MAX_FILE_SIZE // (1024 * 1024)}MB'
    }), 413


@app.errorhandler(404)
def not_found(e):
    """Handle 404 errors."""
    return jsonify({
        'error': 'Not found',
        'message': 'The requested endpoint does not exist'
    }), 404


if __name__ == '__main__':
    print("Starting PRD to JIRA Converter API...")
    print(f"Supported formats: {', '.join(ALLOWED_EXTENSIONS)}")
    print(f"Max file size: {MAX_FILE_SIZE // (1024 * 1024)}MB")
    print("\nAPI Documentation: http://localhost:5000")
    print("Health Check: http://localhost:5000/health")
    print("Convert PRD: POST http://localhost:5000/api/convert")
    print("\nPress Ctrl+C to stop the server\n")

    app.run(debug=True, host='0.0.0.0', port=5001)
