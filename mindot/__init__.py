"""MindOT package entry point."""

__version__ = "0.1.0"

from .mindot import Decision, DecisionCriterion, Method

__all__ = ["Decision", "DecisionCriterion", "Method", "__version__"]

from .mindot import Decision, DecisionCriterion
__all__ = ["Decision", "DecisionCriterion", "__version__"]
