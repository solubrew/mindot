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

## Testing

```bash
pytest test_mindot/
```

## License

See LICENSE file
