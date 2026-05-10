# Multi-Agent Development Workflow System

A multi-agent collaboration system for automated code review and refactoring, built with DeepSeek/MiMo models.

## Features

- **Planner Agent**: Analyzes code repositories, identifies technical debt, and generates refactoring task lists
- **Executor Agent**: Generates refactoring code and creates PRs based on task lists
- **Reviewer Agent**: Performs automated testing and quality review on generated code

## Architecture

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Planner   │────▶│  Executor   │────▶│  Reviewer   │
│    Agent    │     │    Agent    │     │    Agent    │
└─────────────┘     └─────────────┘     └─────────────┘
      │                   │                   │
      └───────────────────┴───────────────────┘
                          │
                    ┌─────▼─────┐
                    │  Workflow │
                    │  Orchestrator │
                    └───────────┘
```

## Quick Start

```bash
# Clone the repository
git clone https://github.com/kennywood007/multi-agent-workflow.git
cd multi-agent-workflow

# Install dependencies
pip install -r requirements.txt

# Configure your API key
cp config/config.yaml.example config/config.yaml
# Edit config.yaml with your API key

# Run the workflow
python main.py --repo /path/to/your/repo
```

## Configuration

Edit `config/config.yaml`:

```yaml
model:
  provider: "deepseek"  # or "mimo"
  api_key: "your-api-key"
  base_url: "https://api.deepseek.com/v1"  # or MiMo endpoint

agents:
  planner:
    model: "deepseek-chat"
    temperature: 0.7
  executor:
    model: "deepseek-coder"
    temperature: 0.3
  reviewer:
    model: "deepseek-chat"
    temperature: 0.5
```

## Usage

### Basic Usage

```python
from core.workflow import WorkflowOrchestrator

# Initialize the workflow
workflow = WorkflowOrchestrator(config_path="config/config.yaml")

# Run analysis on a repository
result = workflow.run(repo_path="/path/to/repo")

# Get refactoring suggestions
for task in result.tasks:
    print(f"Task: {task.description}")
    print(f"Priority: {task.priority}")
```

### Advanced Usage

```python
# Run with custom options
result = workflow.run(
    repo_path="/path/to/repo",
    focus_areas=["security", "performance"],
    max_tasks=10,
    auto_pr=True
)
```

## Project Structure

```
multi-agent-workflow/
├── README.md
├── requirements.txt
├── config/
│   └── config.yaml
├── agents/
│   ├── __init__.py
│   ├── planner.py      # Planner Agent implementation
│   ├── executor.py     # Executor Agent implementation
│   └── reviewer.py     # Reviewer Agent implementation
├── core/
│   ├── __init__.py
│   └── workflow.py     # Main workflow orchestrator
└── main.py             # Entry point
```

## Metrics

- Daily Token consumption: ~3 million tokens
- Code review efficiency improvement: ~60%
- Technical debt resolution time: reduced from 3 days to 0.5 days

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Acknowledgments

Built with DeepSeek and MiMo models for intelligent code analysis and generation.
