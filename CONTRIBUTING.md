# Contributing to Root Cause Analysis Agent

This document provides guidelines for contributing to the RCA agent project.

## Getting Started

1. **Fork and clone** the repository
2. **Create a virtual environment**:
   ```bash
   make dev-install
   ```

3. **Create a feature branch**:
   ```bash
   git checkout -b feature/your-feature-name
   ```

## Development Workflow

### Code Style

We use Black and Ruff for code formatting. Format your code before committing:

```bash
make format
make lint
```

### Testing

Write tests for new functionality:

```bash
# Run all tests
make test

# Run specific test file
uv run pytest tests/test_config.py -v

# Run with coverage
uv run pytest --cov=sregym_rca_agent
```

### Commit Messages

Use clear, descriptive commit messages:

```
feat: Add new observation type for log analysis
fix: Handle MCP connection timeouts gracefully
docs: Update configuration documentation
refactor: Simplify state management logic
test: Add integration tests for SREGym client
```

## Types of Contributions

### Bug Fixes

1. Create an issue describing the bug
2. Create a branch: `git checkout -b fix/issue-description`
3. Add a test that reproduces the bug
4. Fix the bug
5. Ensure tests pass
6. Submit a pull request

### Feature Additions

1. Discuss the feature in an issue first
2. Create a branch: `git checkout -b feature/feature-name`
3. Implement the feature with tests
4. Update documentation
5. Ensure all tests pass
6. Submit a pull request

### Documentation

1. Update README.md or create new docs
2. Ensure code examples are accurate
3. Check for typos and clarity

## Code Organization

### Module Structure

```
sregym_rca_agent/
├── __init__.py           # Package initialization
├── config.py             # Configuration management
├── sregym_client.py      # SREGym API client
├── mcp_tools.py          # MCP tool client
├── rca_agent.py          # Main RCA agent
├── main.py               # CLI entry point
└── examples/             # Example scripts
    ├── __init__.py
    └── simple_rca.py     # Mock example

tests/
├── __init__.py
├── test_config.py        # Config tests
└── test_rca_agent.py     # Agent tests
```

### Adding New Modules

When adding a new module:

1. Create the module in `sregym_rca_agent/`
2. Add type hints to all functions
3. Include docstrings for public APIs
4. Create corresponding test file in `tests/`
5. Update imports in `__init__.py`

## Testing Guidelines

### Test Structure

```python
import pytest
from sregym_rca_agent.module import MyClass

@pytest.fixture
def my_fixture():
    """Setup fixture"""
    return MyClass()

def test_functionality(my_fixture):
    """Test description"""
    result = my_fixture.method()
    assert result == expected
```

### Coverage

Aim for >80% code coverage. Check coverage:

```bash
uv run pytest --cov=sregym_rca_agent tests/
```

## Documentation

### Docstring Format

Use Google-style docstrings:

```python
def function(param1: str, param2: int) -> dict:
    """Brief description.

    Longer description if needed.

    Args:
        param1: Description of param1
        param2: Description of param2

    Returns:
        Description of return value

    Raises:
        ValueError: When param validation fails
    """
```

### README Updates

Keep README.md updated with:
- New features
- Configuration options
- Usage examples
- API changes

## Pull Request Process

1. **Update your branch** with latest main:
   ```bash
   git fetch origin
   git rebase origin/main
   ```

2. **Format and test**:
   ```bash
   make format
   make test
   ```

3. **Push to your fork**:
   ```bash
   git push origin feature/your-feature
   ```

4. **Create PR** on GitHub with:
   - Clear description of changes
   - Reference to related issues
   - Test results
   - Any breaking changes

5. **Address review feedback**:
   - Make requested changes
   - Push updates (doesn't need force push if not rebased)
   - Respond to comments

## Extending the Agent

### Adding New Observation Methods

```python
# In rca_agent.py
def observe_custom_metrics(self, state: RCAState) -> RCAState:
    """Observe custom metrics.

    Args:
        state: Current RCA state

    Returns:
        Updated state with new observations
    """
    try:
        # Implementation
        state.observations.append("Custom observation")
    except Exception as e:
        state.error = str(e)
    return state
```

### Adding New Tools

```python
# In mcp_tools.py
def get_custom_data(self, param: str) -> dict:
    """Get custom data.

    Args:
        param: Input parameter

    Returns:
        Data result
    """
    result = self.call_tool("custom", "operation", param=param)
    return result
```

### Custom Prompts

Override prompts for specific problem types:

```python
class CustomRCAAgent(RCAAgent):
    DIAGNOSIS_PROMPT = """Custom diagnosis prompt..."""
    MITIGATION_PROMPT = """Custom mitigation prompt..."""
```

## Reporting Issues

Include:
- Clear description of the issue
- Steps to reproduce
- Expected vs actual behavior
- Environment details (Python version, OS, etc.)
- Error messages and stack traces
- Code examples if applicable

## Code Review

Reviewers will check:
- Code correctness and style
- Test coverage
- Documentation completeness
- No breaking changes without discussion
- Performance implications

## Questions?

- Check existing issues and discussions
- Review SREGym documentation
- Open a new issue for questions

Thank you for contributing!
