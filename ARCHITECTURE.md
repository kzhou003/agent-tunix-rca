# Architecture Overview

High-level architecture of the Root Cause Analysis Agent system.

## System Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                      RCA Agent System                        │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────────┐                                        │
│  │   RCAAgent       │  ◄─────────────────┐                  │
│  │  - run()         │                    │                  │
│  │  - diagnose()    │                    │  Orchestration   │
│  │  - mitigate()    │                    │                  │
│  └────────┬─────────┘                    │                  │
│           │                              │                  │
│           ├──► SREGymClient ◄────────────┴─────►  SREGym    │
│           │    - submit_diagnosis()      API               │
│           │    - submit_mitigation()                        │
│           │                                                  │
│           ├──► MCPToolClient ◄──────────────────► MCP       │
│           │    - run_kubectl()           Server            │
│           │    - query_prometheus()      (Tools)           │
│           │    - get_traces()                              │
│           │                                                  │
│           └──► Claude API ◄─────────────────────► Anthropic│
│                - messages.create()       API               │
│                - conversation history                       │
│                                                              │
│  ┌──────────────────────────────────────────┐              │
│  │          Configuration (config.py)        │              │
│  │  - SREGymConfig                           │              │
│  │  - LLMConfig                              │              │
│  │  - MCPConfig                              │              │
│  │  - AgentConfig                            │              │
│  └──────────────────────────────────────────┘              │
│                                                              │
└─────────────────────────────────────────────────────────────┘

                ┌─────────────────────────────────┐
                │   External Systems              │
                ├─────────────────────────────────┤
                │  ▪ SREGym (Problem Definition)  │
                │  ▪ Kubernetes (Observability)   │
                │  ▪ Prometheus (Metrics)         │
                │  ▪ Jaeger (Distributed Traces)  │
                │  ▪ Claude API (LLM)             │
                └─────────────────────────────────┘
```

## Component Architecture

### Core Components

#### 1. RCAAgent (`rca_agent.py`)
**Responsibility**: Orchestrate the RCA workflow

**Key Methods**:
- `initialize()` - Fetch problem context
- `observe_system()` - Gather observations
- `diagnose()` - Perform diagnosis
- `mitigate()` - Generate mitigation
- `run()` - Execute full workflow

**State Management**:
- Uses `RCAState` pydantic model
- Maintains conversation history
- Tracks current workflow stage

#### 2. SREGymClient (`sregym_client.py`)
**Responsibility**: HTTP API communication with SREGym

**Key Methods**:
- `get_status()` - Get evaluation stage
- `get_problem()` - Fetch problem metadata
- `get_app()` - Get app configuration
- `submit_diagnosis()` - Send diagnosis
- `submit_mitigation()` - Send mitigation

**Protocol**: HTTP REST API
**Base URL**: Configurable (default: `http://localhost:8000`)

#### 3. MCPToolClient (`mcp_tools.py`)
**Responsibility**: Execute tools via MCP protocol

**Key Methods**:
- `run_kubectl()` - Execute kubectl commands
- `query_prometheus()` - Query metrics
- `get_traces()` - Retrieve traces from Jaeger
- `submit_solution()` - Submit via MCP

**Protocol**: HTTP POST to MCP endpoints
**Base URL**: Configurable (default: `http://localhost:5000`)

#### 4. Config Management (`config.py`)
**Responsibility**: Load and manage configuration

**Data Classes**:
- `SREGymConfig` - SREGym connection settings
- `LLMConfig` - Claude API settings
- `MCPConfig` - MCP tool settings
- `AgentConfig` - Complete configuration

**Environment Variables**: Loaded from `.env` file

### Data Flow

```
1. INITIALIZATION
   Agent.run()
   └─► initialize()
       ├─► SREGymClient.get_problem()
       └─► SREGymClient.get_app()
       └─► RCAState created

2. OBSERVATION
   initialize() → observe_system()
   ├─► MCPToolClient.run_kubectl("get pods")
   ├─► MCPToolClient.run_kubectl("get events")
   └─► MCPToolClient.query_prometheus()
   └─► Observations added to RCAState

3. DIAGNOSIS
   observe_system() → diagnose()
   ├─► Format prompt with observations
   ├─► Send to Claude API
   ├─► Parse response
   ├─► SREGymClient.submit_diagnosis()
   └─► Diagnosis stored in RCAState

4. MITIGATION
   diagnose() → mitigate()
   ├─► Format prompt with diagnosis
   ├─► Send to Claude API
   ├─► Parse response
   ├─► SREGymClient.submit_mitigation()
   └─► Mitigation stored in RCAState

5. COMPLETION
   Return RCAState with results
```

## Data Models

### RCAState
```python
@dataclass
class RCAState:
    problem_id: Optional[str]           # Problem identifier
    problem_description: Optional[str]  # Problem details
    app_info: Optional[dict]            # Application metadata
    observations: list[str]             # Gathered observations
    diagnosis: Optional[str]            # Root cause analysis
    mitigation: Optional[str]           # Remediation steps
    current_stage: str                  # Workflow stage
    error: Optional[str]                # Error message if any
```

### Configuration Classes
```python
@dataclass
class SREGymConfig:
    api_url: str                        # SREGym API endpoint
    agent_name: str                     # Agent identifier
    timeout: int                        # Request timeout

@dataclass
class LLMConfig:
    api_key: str                        # Anthropic API key
    model: str                          # Model identifier
    temperature: float                  # Sampling temperature
    max_tokens: int                     # Max response tokens

@dataclass
class MCPConfig:
    kubectl_enabled: bool               # Enable kubectl tools
    prometheus_enabled: bool            # Enable Prometheus queries
    jaeger_enabled: bool                # Enable Jaeger traces
    submit_enabled: bool                # Enable submission tool

@dataclass
class AgentConfig:
    sregym: SREGymConfig                # SREGym config
    llm: LLMConfig                      # LLM config
    mcp: MCPConfig                      # MCP config
    debug: bool                         # Debug logging
```

## Integration Points

### SREGym Integration
**Endpoint**: `http://localhost:8000`
**Methods**:
- `GET /status` - Get current evaluation stage
- `GET /get_problem` - Get problem metadata
- `GET /get_app` - Get app information
- `POST /submit` - Submit solution

**Payload Format** (POST /submit):
```json
{
  "solution_type": "diagnosis|mitigation",
  "solution": "solution content"
}
```

### MCP Integration
**Endpoints**:
- `http://localhost:5000/kubectl_mcp_tools`
- `http://localhost:5000/prometheus`
- `http://localhost:5000/jaeger`
- `http://localhost:5000/submit`

**Request Format**:
```json
{
  "operation": "operation_name",
  "param1": "value1",
  "param2": "value2"
}
```

### Claude Integration
**API**: `https://api.anthropic.com/v1/messages`
**Method**: HTTP POST
**Key Features**:
- Conversation history maintained
- Structured prompts for diagnosis/mitigation
- JSON response parsing

## Error Handling

```
Error Flow:
├─► API Connection Errors
│   └─► Set state.error, log warning, continue workflow
├─► JSON Parse Errors
│   └─► Store raw response as fallback
├─► Timeout Errors
│   └─► Retry with exponential backoff
└─► State Validation Errors
    └─► Log error, mark stage as failed
```

## Extension Points

### Custom Observation Methods
```python
class CustomRCAAgent(RCAAgent):
    def observe_custom(self, state: RCAState) -> RCAState:
        # Custom observation logic
        return state
```

### Custom Prompts
```python
class CustomRCAAgent(RCAAgent):
    DIAGNOSIS_PROMPT = """Custom diagnosis prompt..."""
    MITIGATION_PROMPT = """Custom mitigation prompt..."""
```

### Custom Tools
```python
class CustomMCPClient(MCPToolClient):
    def custom_tool(self, param: str) -> dict:
        return self.call_tool("custom", "operation", param=param)
```

## Deployment Considerations

### Requirements
- Python 3.10+
- Network access to:
  - SREGym API
  - MCP server
  - Anthropic API
  - Kubernetes API (via MCP)
  - Prometheus (via MCP)
  - Jaeger (via MCP)

### Configuration
- Environment variables via `.env`
- Timeout settings for network requests
- Debug logging for troubleshooting

### Scalability
- Stateless agent design (state passed between methods)
- No persistent data storage
- Configurable timeouts for long operations
- Connection pooling via requests.Session

## Performance Characteristics

| Operation | Typical Duration |
|-----------|-----------------|
| Initialize | <1s |
| Gather observations | 2-5s |
| Claude diagnosis | 5-20s |
| Submit diagnosis | <1s |
| Claude mitigation | 5-20s |
| Submit mitigation | <1s |
| **Total workflow** | **~20-50s** |

## Security Considerations

1. **API Keys**: Stored in environment variables, never logged
2. **Network**: HTTP connections (add HTTPS in production)
3. **Input Validation**: All user inputs validated via Pydantic
4. **Error Messages**: Sanitized before logging
5. **Access Control**: Configure via SREGym authentication

## Testing Architecture

```
tests/
├── test_config.py       # Configuration tests
│   ├── test_sregym_config_defaults()
│   ├── test_load_config_requires_api_key()
│   └── test_load_config_with_env_vars()
│
└── test_rca_agent.py    # Agent tests
    ├── test_rca_state_creation()
    ├── test_diagnosis_prompt_formatting()
    └── test_mitigation_prompt_formatting()
```

## Future Enhancements

- [ ] Async operation support (asyncio)
- [ ] Streaming responses from Claude
- [ ] Multi-turn conversation for clarifications
- [ ] Tool result caching
- [ ] Metrics collection and reporting
- [ ] Custom observation plugins
- [ ] Batch problem processing
- [ ] Performance profiling
