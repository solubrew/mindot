"""MindOT package entry point."""

__version__ = "0.1.0"

# Canonical classes from mindot.mindot (Phase 1 home)
from mindot.mindot import (
    Decision,
    DecisionCriterion,
    MindOT,
    Model,
    Method,
)

# Decision classes from mindot.decisions (Phase 4A — wired to engines)
from mindot.decisions import (
    DecisionContext,
    DecisionOption,
    DecisionResult,
    DecisionTracking,
    DecisionType,
)

# Supporting classes
from mindot.models import MLMethod

__all__ = [
    "__version__",
    # core
    "Decision",
    "DecisionCriterion",
    "DecisionContext",
    "DecisionOption",
    "DecisionResult",
    "DecisionTracking",
    "DecisionType",
    # engines
    "MindOT",
    "Method",
    "Model",
    "MLMethod",
]
