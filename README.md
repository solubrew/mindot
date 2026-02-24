# Mind of Theseus (MindOT)

Mind of Theseus is a decision engine designed to use multiple methods and models to direct decision making.

## Features

- **Engine**: Coordinates multiple decision methods.
- **Methods**: Implement various logic for evaluating options:
  - `OptionWeigher`: Multi-criteria decision analysis (MCDA).
  - `OutcomeSimulator`: Monte Carlo simulations and "what-if" analysis.
  - `RuleEngine`: Condition-action rules.
  - `DecisionTree`: Visual flowchart reasoning.
  - `BayesianNetwork`: Probabilistic inference.
  - `ABTest`: Parallel decision testing.
  - `StakeholderApproval`: Human-in-the-loop approval gates.
- **Learning Loop**: Track decisions and outcomes to adjust future logic.
- **Confidence & Explanation**: Every decision includes a certainty level and natural language rationale.
- **Models**: Provide data or predictions from different sources (AI, statistical, rules).
- **Extensible**: Easily add new methods and models.
- **Integrations**:
  - `GlainModel`: Integration with the Glain context engine.
  - `MindOTTool`: Integration with SenBot as a registered tool.

## Integrations

### Glain Integration

Use `GlainModel` to provide context-aware data for your decisions.

```python
from mindot.integration import GlainModel

glain_model = GlainModel("KnowledgeBase", db_path="my_context.db")
# The model will use Glain to query for context during evaluation
```

### SenBot Integration

Expose MindOT to your SenBot agents.

```python
from mindot.integration import MindOTTool
from mindot.core import Engine

engine = Engine([...])
mindot_tool = MindOTTool(engine)

# Add to SenBot agent tools
# agent.add_tool(mindot_tool)
```

## Basic Usage

```python
from mindot.core import Engine
from mindot.models import SampleModel
from mindot.methods import SimpleDecisionMethod

# Define models
model_a = SampleModel("ModelA", {"task": "approve"})
model_b = SampleModel("ModelB", {"task": "approve"})

# Define a decision method
method = SimpleDecisionMethod("Consensus", [model_a, model_b])

# Initialize the engine
engine = Engine([method])

# Make a decision
decisions = engine.decide({"target": "task"})

for d in decisions:
    print(f"Outcome: {d.outcome}, Reasoning: {d.reasoning}")
```

## Running Tests

```bash
pytest
```
