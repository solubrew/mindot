# MindOT CLI

MindOT (Mind Operational Technology) provides decision-making and analysis capabilities.

## Installation

```bash
pip install mindot
```

## Usage

### Basic Import

```python
from mindot import MindOT

# Initialize MindOT
mt = MindOT()

# Run analysis
result = mt.analyze(data)
```

### Core Modules

| Module | Description |
|--------|-------------|
| `mindot.core` | Core decision engine |
| `mindot.advanced` | Advanced analysis methods |
| `mindot.bayesian` | Bayesian inference |
| `mindot.mcda` | Multi-criteria decision analysis |
| `mindot.trees` | Decision tree implementations |

### Examples

```python
# Bayesian Analysis
from mindot.bayesian import BayesianAnalyzer
analyzer = BayesianAnalyzer()
result = analyzer.infer(evidence)

# MCDA
from mindot.mcda import MCDA
mcda = MCDA(criteria=['cost', 'quality', 'time'])
scores = mcda.rank(alternatives)

# Decision Trees
from mindot.trees import DecisionTree
tree = DecisionTree()
tree.train(X, y)
prediction = tree.predict(new_data)
```

## Arguments

### Global Options

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--log-level` | str | INFO | Logging level (DEBUG, INFO, WARNING, ERROR) |
| `-h, --help` | - | - | Show help message |

### Subcommands

#### decompose

Decompose a task into subtasks.

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `task` | str | - | The task to decompose (required) |
| `--depth` | int | 3 | Depth of decomposition |

#### ab_test

Run A/B test analysis.

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--variant-a` | str | A | Variant A name |
| `--variant-b` | str | B | Variant B name |

#### bayesian

Run Bayesian inference.

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--samples` | int | 1000 | Number of samples |

#### mcda

Multi-criteria decision analysis.

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--criteria` | int | 3 | Number of criteria |

#### simulation

Simulation module.

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--steps` | int | 100 | Number of simulation steps |

### Examples

```bash
# Decompose a task
mindot decompose "build a website" --depth 4

# Run A/B test
mindot ab_test --variant-a control --variant-b treatment

# Bayesian inference
mindot bayesian --samples 5000

# MCDA analysis
mindot mcda --criteria 5

# Run simulation
mindot simulation --steps 1000
```

## Testing

```bash
pytest test_mindot/
```

## License

See LICENSE file
