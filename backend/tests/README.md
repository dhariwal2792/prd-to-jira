# Test Suite Documentation

## Overview
This test suite provides comprehensive unit testing for the PRD to JIRA converter application with **90.77% code coverage**.

## Quick Start

### 1. Activate Virtual Environment
```bash
source venv/bin/activate
```

### 2. Run All Tests
```bash
pytest -v
```

### 3. Run Tests with Coverage
```bash
pytest --cov=src --cov=app --cov-report=term-missing --cov-report=html
```

### 4. View Coverage Report
```bash
open htmlcov/index.html
```

## Test Structure

```
tests/
├── __init__.py
├── test_app.py              # Flask API endpoint tests
├── test_app_extended.py     # Extended API tests for coverage
├── test_config.py           # Configuration management tests
├── test_jira_formatter.py   # JIRA formatting tests
├── test_llm_client.py       # LLM client tests
├── test_llm_provider.py     # LLM provider factory tests
├── test_ollama_client.py    # Ollama client tests
├── test_prd_parser.py       # PRD parser tests
├── test_session_manager.py  # Session management tests
└── test_story_agent.py      # Story enhancement agent tests
```

## Running Specific Tests

### Run a Single Test File
```bash
pytest tests/test_config.py -v
```

### Run a Specific Test Class
```bash
pytest tests/test_config.py::TestConfig -v
```

### Run a Specific Test Method
```bash
pytest tests/test_config.py::TestConfig::test_default_config -v
```

### Run Tests Matching a Pattern
```bash
pytest -k "test_create" -v
```

## Coverage Options

### Generate Multiple Report Formats
```bash
pytest --cov=src --cov=app \
  --cov-report=term-missing \
  --cov-report=html \
  --cov-report=json \
  --cov-report=xml
```

### Set Coverage Threshold
```bash
pytest --cov=src --cov=app --cov-fail-under=90
```

### Coverage with Missing Lines
```bash
pytest --cov=src --cov=app --cov-report=term-missing
```

## Test Configuration

### pytest.ini
Configuration file sets:
- Test discovery patterns
- Coverage options
- Output formatting
- Default markers

### .coveragerc
Coverage configuration sets:
- Source directories
- Exclusions
- Report formatting

## Dependencies

Required testing packages:
```
pytest>=7.4.0
pytest-cov>=4.1.0
pytest-mock>=3.15.0
requests-mock>=1.12.0
coverage>=7.12.0
```

## Test Coverage by Module

| Module | Coverage | Status |
|--------|----------|--------|
| src/config.py | 100.00% | ✅ Excellent |
| src/llm_provider.py | 100.00% | ✅ Excellent |
| src/ollama_client.py | 97.50% | ✅ Excellent |
| src/llm_client.py | 96.88% | ✅ Excellent |
| src/session_manager.py | 96.77% | ✅ Excellent |
| src/story_agent.py | 95.92% | ✅ Excellent |
| src/jira_formatter.py | 92.73% | ✅ Good |
| app.py | 88.84% | ✅ Good |
| src/prd_parser.py | 58.67% | ⚠️ Moderate |
| **Overall** | **90.77%** | ✅ **Exceeds Target** |

## Common Testing Patterns

### Mocking External Dependencies
```python
from unittest.mock import Mock, patch

@patch('module.ExternalClass')
def test_function(mock_external):
    mock_external.return_value = Mock()
    # Your test code
```

### Testing Flask Endpoints
```python
def test_endpoint(client):
    response = client.get('/api/endpoint')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['key'] == 'value'
```

### Testing Exceptions
```python
def test_raises_exception():
    with pytest.raises(ValueError, match="error message"):
        function_that_raises()
```

## Continuous Integration

### GitHub Actions Example
```yaml
- name: Run tests
  run: |
    source venv/bin/activate
    pytest --cov=src --cov=app --cov-report=xml --cov-fail-under=90
```

## Troubleshooting

### Tests Not Found
- Ensure test files start with `test_`
- Ensure test classes start with `Test`
- Ensure test methods start with `test_`
- Check pytest.ini configuration

### Import Errors
- Activate virtual environment
- Install dependencies: `pip install -r requirements.txt`
- Check PYTHONPATH

### Coverage Not Accurate
- Clear cache: `rm -rf .pytest_cache __pycache__`
- Re-run with fresh coverage: `coverage erase && pytest --cov`

## Best Practices

1. **Test Isolation**: Each test should be independent
2. **Mock External Calls**: Mock API calls, database operations, file I/O
3. **Clear Test Names**: Use descriptive names that explain what's being tested
4. **Arrange-Act-Assert**: Structure tests with setup, execution, and verification
5. **Edge Cases**: Test boundary conditions and error scenarios
6. **Coverage Goal**: Maintain 90%+ coverage for production code

## Additional Resources

- [pytest documentation](https://docs.pytest.org/)
- [pytest-cov documentation](https://pytest-cov.readthedocs.io/)
- [Coverage.py documentation](https://coverage.readthedocs.io/)

## Test Summary

- ✅ 178 tests total
- ✅ 176 passed
- ✅ 2 skipped (PDF/DOCX parsing - optional dependencies)
- ✅ 90.77% coverage (exceeds 90% requirement)
- ✅ All critical paths tested
- ✅ Comprehensive error handling coverage
