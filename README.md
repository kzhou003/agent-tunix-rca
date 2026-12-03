# Root Cause Analysis Agent for SREGym

An intelligent root cause analysis (RCA) agent system that integrates with [SREGym](https://github.com/alibaba/SREGym) to automatically diagnose and mitigate system failures. This agent leverages Claude AI to analyze system observations and provide actionable solutions for Kubernetes environments.

## Features

- **Automated System Diagnosis**: Uses Claude AI to analyze system observations and identify root causes
- **Mitigation Planning**: Generates actionable remediation steps
- **SREGym Integration**: Full integration with SREGym's HTTP API and MCP tools
- **Kubernetes-Native**: Leverages kubectl commands to observe Kubernetes environments
- **Metrics Integration**: Connects to Prometheus for system metrics
- **Distributed Tracing**: Uses Jaeger traces for deeper diagnostics
- **Conversation History**: Maintains multi-turn conversations for contextual RCA

## Quick Start

For a more detailed setup guide, see [QUICK_START.md](QUICK_START.md).

### Prerequisites

- Python 3.10+
- [uv](https://docs.astral.sh/uv/) package manager
- Anthropic API key
- Access to SREGym (optional for mock examples)

### Installation

1. Clone the repository:
```bash
git clone <repo-url>
cd sregym-rca-agent
```

2. Install dependencies:
```bash
make dev-install
```

3. Configure environment:
```bash
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```
   Make sure to obtain your API key from the [Anthropic Console](https://console.anthropic.com/).

### Running the Agent

To run against a live SREGym instance:
```bash
export ANTHROPIC_API_KEY=your_api_key_here
export SREGYM_API_URL=http://localhost:8000
make run
```

To run a mock example (no SREGym required):
```bash
export ANTHROPIC_API_KEY=your_api_key_here
make run-simple
```

## Architecture

For a detailed architecture overview, see [ARCHITECTURE.md](ARCHITECTURE.md).

### Components

#### `RCAAgent`
The main agent orchestrating the RCA workflow:
- **Initialize**: Retrieves problem and application context
- **Observe**: Gathers system observations via kubectl, Prometheus, and Jaeger
- **Diagnose**: Uses Claude to analyze observations and determine root cause
- **Mitigate**: Generates remediation steps based on diagnosis

#### `SREGymClient`
HTTP client for interacting with SREGym API:
- `get_status()` - Get current evaluation stage
- `get_problem()` - Retrieve problem metadata
- `get_app()` - Get deployed application info
- `submit_diagnosis()` - Submit diagnosis for evaluation
- `submit_mitigation()` - Submit mitigation steps

#### `MCPToolClient`
Client for accessing MCP (Model Context Protocol) tools:
- `run_kubectl()` - Execute kubectl commands
- `query_prometheus()` - Query system metrics
- `get_traces()` - Retrieve distributed traces from Jaeger
- `submit_solution()` - Submit solutions via MCP

#### `RCAState`
Workflow state model tracking:
- Problem ID and description
- Application information
- Observations gathered
- Diagnosis and mitigation steps
- Current workflow stage
- Any errors encountered

### Configuration

Configuration is managed via environment variables in `.env`:

```env
# Anthropic API
ANTHROPIC_API_KEY=sk-ant-...

# SREGym Configuration
SREGYM_API_URL=http://localhost:8000
SREGYM_AGENT_NAME=rca-agent
SREGYM_TIMEOUT=300

# MCP Server Configuration
MCP_KUBECTL_ENABLED=true
MCP_PROMETHEUS_ENABLED=true
MCP_JAEGER_ENABLED=true
MCP_SUBMIT_ENABLED=true

# Agent Configuration
LLM_MODEL=claude-3-5-sonnet-20241022
LLM_TEMPERATURE=0.7
DEBUG=false
```

## Usage Examples

### Basic Usage

```python
from sregym_rca_agent.config import load_config
from sregym_rca_agent.rca_agent import RCAAgent

# Load configuration from environment
config = load_config()

# Create and run agent
agent = RCAAgent(config)
state = agent.run()

# Check results
if state.error:
    print(f"Error: {state.error}")
else:
    print(f"Diagnosis: {state.diagnosis}")
    print(f"Mitigation: {state.mitigation}")
```

### Direct State Management

```python
from sregym_rca_agent.rca_agent import RCAState, RCAAgent

# Create state manually
state = RCAState(
    problem_id="pod_crash",
    problem_description="Pod is crashing",
    observations=["Pod in CrashLoopBackOff", "Memory usage high"]
)

# Process through workflow
agent = RCAAgent(config)
state = agent.diagnose(state)
state = agent.mitigate(state)
```

## Development

### Running Tests

```bash
make test
```

### Code Formatting

```bash
make format
make lint
```

### Available Make Commands

```bash
make help                # Show all commands
make install             # Install dependencies
make dev-install         # Install with dev dependencies
make run                 # Run the RCA agent
make run-simple          # Run simple mock example
make test                # Run tests
make lint                # Check code style
make format              # Format code
make clean               # Clean build artifacts
```

## Integration with SREGym

### Prerequisites

1. SREGym running on `http://localhost:8000` (or configured URL)
2. MCP server accessible for tool execution
3. Kubernetes cluster with deployed applications

### Workflow

The agent follows this automated workflow:

1. **Problem Discovery**: Agent queries SREGym for current problem details
2. **Data Collection**: Agent gathers observations via:
   - kubectl commands for pod and event information
   - Prometheus queries for system metrics
   - Jaeger for distributed traces
3. **Analysis**: Claude AI analyzes collected observations
4. **Diagnosis**: Agent submits root cause diagnosis to SREGym
5. **Mitigation**: Agent generates and submits remediation steps
6. **Evaluation**: SREGym evaluates solution correctness

### Problem Types Supported

The agent can handle any problem in SREGym's 86 problem suite:
- System/Application software failures
- Misconfiguration failures
- Kubernetes management failures
- Network failures
- Security failures
- Hardware component failures
- And more...

## Implementation Details

### Agent Workflow

The `RCAAgent.run()` method executes:

1. **Initialization Phase**
   - Fetch problem and app context from SREGym
   - Initialize conversation history

2. **Observation Phase**
   - Execute kubectl commands to get pod/event status
   - Query Prometheus for system metrics
   - Retrieve recent traces from Jaeger

3. **Diagnosis Phase**
   - Format observations into structured prompt
   - Query Claude with diagnostic prompt
   - Parse response as JSON diagnosis
   - Submit to SREGym for evaluation

4. **Mitigation Phase**
   - Generate mitigation steps based on root cause
   - Query Claude for remediation plan
   - Submit mitigation to SREGym
   - Await evaluation results

### Extending the Agent

To customize the agent:

1. **Override prompts** in `RCAAgent`:
   ```python
   agent.DIAGNOSIS_PROMPT = "Your custom prompt..."
   ```

2. **Add new tools** by extending `MCPToolClient`:
   ```python
   def get_logs(self, pod: str) -> str:
       return self.run_kubectl(f"logs {pod}")
   ```

3. **Create custom observation functions**:
   ```python
   def observe_logs(self, state: RCAState) -> RCAState:
       # Custom observation logic
       return state
   ```

## Troubleshooting

### Common Issues

#### SREGym Connection Problems
If you're having trouble connecting to SREGym:

```bash
# Verify SREGym is running
curl http://localhost:8000/status

# Check configured URL
cat .env | grep SREGYM_API_URL
```

#### MCP Tool Access Issues
To test if MCP tools are accessible:

```bash
# Test kubectl access
curl http://localhost:5000/kubectl_mcp_tools \
  -X POST -H "Content-Type: application/json" \
  -d '{"operation":"run","command":"get nodes"}'
```

#### Missing or Invalid API Key
Ensure your Anthropic API key is properly configured:

```bash
# Ensure API key is set
echo $ANTHROPIC_API_KEY

# Or add to .env file
ANTHROPIC_API_KEY=sk-ant-...
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for detailed guidelines on how to contribute to this project.

## License

MIT License

## References

- [SREGym Documentation](https://github.com/alibaba/SREGym)
- [Claude API Documentation](https://docs.anthropic.com/)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)

## Support

Need help? Here's how to get assistance:

1. **Check the [Troubleshooting](#troubleshooting) section** for common issues and solutions
2. **Review the [SREGym documentation](https://github.com/alibaba/SREGym)** for SREGym-specific questions
3. **Browse existing issues** in this repository to see if your question has been answered
4. **Create a new issue** in the repository if you can't find a solution

When reporting issues, please include:
- Your environment details (Python version, OS, etc.)
- Error messages or logs
- Steps to reproduce the problem
