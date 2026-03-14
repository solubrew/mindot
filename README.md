# MindOT - Task Decomposition Engine

MindOT is an intelligent task decomposition engine that breaks down complex tasks into structured hierarchies.

## Features

- **Task Decomposition**: Break complex tasks into manageable sub-tasks
- **Hierarchical Planning**: Create Project → Operation → Job → Task structures
- **CLI Interface**: Easy command-line interaction
- **Configurable**: Flexible configuration via pyproject.toml

## Installation

```bash
pip install -e .
```

## Usage

```bash
# Decompose a task
mindot "Build a web application"

# With depth
mindot "Build a web application" -d 3

# With context
mindot "Add authentication" -c "Using OAuth2"
```

## Development

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest tests/ -v
```

## License

MIT License
