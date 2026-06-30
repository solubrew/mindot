# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||
"""
---
<(META)>:
    docid:
    name:
    description: >
        Mind of Theseus (MindOT) Core Components.
    version: 0.0.0.0.0.0
    authority: filesystem
    security: seclvl2
    <(WT)>: -32
"""

# -*- coding: utf-8 -*-
# ======================================Standard Library Modules======================================================||
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from os.path import abspath, dirname, join
from typing import TYPE_CHECKING, Any, Optional

# ======================================3rd Party Library Modules=====================================================||

# ======================================Solutions Brewer Library Modules==============================================||
from kahndor import kahndor
from kahndor.logma import Logma

# ====================================================================================================================||
here = join(dirname(__file__), "")
log = True
logma = Logma(__name__)

# ====================================================================================================================||
pxcfg = join(here, "_data_", "mindot.yaml")


# ====================================================================================================================||
class Decision:
    """
    Represents a decision result, including the outcome, reasoning, confidence, and explanation.
    """

    def __init__(
        self,
        outcome: Any,
        confidence: float = 1.0,
        explanation: str = "",
        reasoning: Optional[dict[str, Any]] = None,
        metadata: Optional[dict[str, Any]] = None,
    ) -> None:
        self.outcome = outcome
        self.confidence = confidence
        self.explanation = explanation
        self.reasoning = reasoning or {}
        self.metadata = metadata or {}

    def to_dict(self) -> dict[str, Any]:
        """
        Returns a dictionary representation of the decision, suitable for agent memory injection.
        """
        return {
            "outcome": self.outcome,
            "confidence": self.confidence,
            "explanation": self.explanation,
            "reasoning": self.reasoning,
            "metadata": self.metadata,
        }

    def __repr__(self) -> str:
        return f"Decision(outcome={self.outcome}, confidence={self.confidence}, explanation='{self.explanation}', reasoning={self.reasoning}, metadata={self.metadata})"


@dataclass
class DecisionCriterion:
    """Decision Criterion for routing decisions."""
    
    id: str
    name: str
    condition: Any  # Callable[[dict[str, Any]], bool]
    weight: float = 1.0
    description: str = ""
    
    @classmethod
    def check_condition(cls, context: dict[str, Any]) -> bool:
        """Check if condition is met in context."""
        return False


class Method(ABC):
    """
    Abstract base class for decision-making methods.
    Methods evaluate options and produce decisions.
    """
    
    def __init__(self, name: str, models: Optional[list["Model"]] = None) -> None:
        self.name = name
        self.models = models or []
    
    @abstractmethod
    def evaluate(self, context: dict[str, Any]) -> Decision:
        """Evaluate options and produce a decision."""
        pass


class Model(ABC):
    """
    Abstract base class for models that provide data or predictions.
    """
    
    def __init__(self, name: str) -> None:
        self.name = name
    
    @abstractmethod
    def predict(self, input_data: Any) -> Any:
        """Make a prediction based on input data."""
        pass


class MindOT:
    """
    Decision Engine Manager for MindOT.
    """

    def __init__(
        self,
        methods: Optional[list[Method]] = None,
        cfg: Optional[dict[str, Any]] = None,
    ) -> None:
        """Initialize MindOT with optional methods and configuration."""
        self.config = kahndor.Instruct(pxcfg).select("MindOT").override(cfg)
        self.methods: list[Method] = methods or []
        self._last_context: dict[str, Any] = {}
        self._on_reevaluation_callbacks: list[Any] = []

    def list_decision_engines(self) -> list[str]:
        """List available decision engines."""
        return ["DecisionRouterEngine", "DecisionEngine"]

    def get_decision_engine(self, name: str) -> Optional[Any]:
        """Get a decision engine by name."""
        from mindot.engines import DecisionRouterEngine, DecisionEngine
        engines: dict[str, type] = {
            "DecisionRouterEngine": DecisionRouterEngine,
            "DecisionEngine": DecisionEngine,
        }
        return engines.get(name)

    def select_decision_engine(self, name: Optional[str] = None) -> Any:
        """Select a decision engine by name or auto-select."""
        if name is None:
            return self._decide_decision_engine()
        engine_cls = self.get_decision_engine(name)
        if engine_cls:
            return engine_cls()
        return self._decide_decision_engine()

    def run_decision_engine(self, engine: Any) -> Decision:
        """Run a decision engine and return the decision."""
        return engine.evaluate()

    def _decide_decision_engine(self, context: Optional[dict[str, Any]] = None) -> Any:
        """Auto-select appropriate decision engine."""
        from mindot.engines import DecisionRouterEngine
        return DecisionRouterEngine(context=context)

    def add_method(self, method: Method) -> None:
        """Add a decision method to the engine."""
        self.methods.append(method)

    def decide(self, context: dict[str, Any]) -> list[Decision]:
        """Execute all registered methods and return decisions."""
        self._last_context = context.copy()
        decisions: list[Decision] = []
        for method in self.methods:
            result = method.evaluate(context)
            if isinstance(result, Decision):
                decisions.append(result)
            else:
                decisions.append(Decision(outcome=result, reasoning={"method": method.name}))
        return decisions

    def reevaluate(self, new_context_update: Optional[dict[str, Any]] = None) -> list[Decision]:
        """Re-evaluate with updated context."""
        if new_context_update:
            self._last_context.update(new_context_update)
        decisions = self.decide(self._last_context)
        for callback in self._on_reevaluation_callbacks:
            callback(decisions)
        return decisions

    def on_reevaluation(self, callback: Any) -> None:
        """Register a callback for re-evaluation events."""
        self._on_reevaluation_callbacks.append(callback)


# ====================================================================================================================||

# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||
