# MindOT - Mind Operating Technology

MindOT is a decision engine for complex trade-offs and task prioritization.

## Installation

```bash
pip install mindot
```

## Usage

```python
from mindot import decompose

# Decompose a complex task
result = decompose(task="Build a house", depth=3)
```

## CLI

```bash
mindot decompose "Build a house" --depth 3
```

## License

MIT
