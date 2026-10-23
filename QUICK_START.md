# Quick Start Guide

Get the RCA agent running in 5 minutes.

## 1. Prerequisites

- Python 3.10+
- [uv](https://docs.astral.sh/uv/installation/) installed
- Anthropic API key (get one at https://console.anthropic.com)

## 2. Setup

```bash
# Clone and enter directory
cd /home/kzhoulatte/Documents/sregym-rca-agent

# Copy environment template
cp .env.example .env

# Edit .env and add your Anthropic API key
# ANTHROPIC_API_KEY=sk-ant-xxxxx
```

## 3. Install Dependencies

```bash
# Using Make (recommended)
make dev-install

# Or using uv directly
uv sync --all-extras
```

## 4. Run the Mock Example

Test the agent without needing SREGym:

```bash
# Make sure API key is in .env
make run-simple
```

Expected output:
```
INFO:sregym_rca_agent.examples.simple_rca:Starting mock RCA example
INFO:sregym_rca_agent.examples.simple_rca:Mock problem: test_pod_crash
...
Mock RCA example completed successfully!
```

## 5. Integrate with SREGym

To run against a live SREGym instance:

```bash
# Start SREGym (in another terminal)
cd /home/kzhoulatte/Documents/SREGym
python main.py

# In another terminal, run the agent
export ANTHROPIC_API_KEY=your_key
export SREGYM_API_URL=http://localhost:8000
make run
```

## Common Commands

```bash
# View all commands
make help

# Run tests
make test

# Format code
make format

# Check code style
make lint

# Clean build artifacts
make clean
```

## Troubleshooting

### "ModuleNotFoundError: No module named 'sregym_rca_agent'"
- Run `make dev-install` to ensure dependencies are installed
- Check that you're in the correct directory

### "ANTHROPIC_API_KEY environment variable is required"
- Set your API key: `export ANTHROPIC_API_KEY=sk-ant-xxxxx`
- Or add to `.env` file

### "Connection refused" when connecting to SREGym
- Verify SREGym is running: `curl http://localhost:8000/status`
- Check `SREGYM_API_URL` in `.env`

## Next Steps

- Read [README.md](README.md) for full documentation
- Check [examples/simple_rca.py](sregym_rca_agent/examples/simple_rca.py) for usage patterns
- Review [CONTRIBUTING.md](CONTRIBUTING.md) to extend the agent

## Project Structure

```
sregym-rca-agent/
├── sregym_rca_agent/          # Main package
│   ├── config.py             # Configuration
│   ├── sregym_client.py      # SREGym API client
│   ├── mcp_tools.py          # MCP tools
│   ├── rca_agent.py          # Main agent
│   ├── main.py               # CLI entry
│   └── examples/             # Example scripts
├── tests/                    # Test suite
├── Makefile                  # Commands
├── pyproject.toml           # Python config
├── .env.example             # Config template
└── README.md                # Full documentation
```

## Key Concepts

### RCA Workflow

1. **Initialize** - Get problem and app context
2. **Observe** - Gather system observations
3. **Diagnose** - Use Claude to find root cause
4. **Mitigate** - Generate fix steps

### Integration Points

- **SREGym API** - HTTP API at `/status`, `/problem`, `/submit`
- **MCP Tools** - kubectl, Prometheus, Jaeger, submit
- **Claude API** - AI-powered diagnosis and mitigation

## Environment Variables

Essential:
- `ANTHROPIC_API_KEY` - Your API key

Optional:
- `SREGYM_API_URL` - SREGym endpoint (default: http://localhost:8000)
- `LLM_MODEL` - Claude model (default: claude-3-5-sonnet-20241022)
- `DEBUG` - Enable debug logging (default: false)

See `.env.example` for all options.

## Support

- [README.md](README.md) - Full documentation
- [GitHub Issues](https://github.com/alibaba/SREGym/issues) - Report problems
- [SREGym Docs](https://github.com/alibaba/SREGym) - Platform documentation
