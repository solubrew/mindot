"""
Mind of Theseus (MindOT) Core Components.
"""
from typing import List, Dict, Any, Optional
from abc import ABC, abstractmethod


class Model(ABC):
    """
    Base class for models that provide data or predictions for decision making.
    """
    def __init__(self, name: str):
        self.name = name

    @abstractmethod
    def predict(self, input_data: Any) -> Any:
        pass


class Method(ABC):
    """
    Base class for decision-making methods.
    Methods use models to evaluate options and make decisions.
    """
    def __init__(self, name: str, models: Optional[List[Model]] = None):
        self.name = name
        self.models = models or []

    @abstractmethod
    def evaluate(self, context: Dict[str, Any]) -> Any:
        pass


class Decision:
    """
    Represents a decision result, including the outcome, reasoning, confidence, and explanation.
    """
    def __init__(self, outcome: Any, confidence: float = 1.0, explanation: str = "", reasoning: Optional[Dict[str, Any]] = None):
        self.outcome = outcome
        self.confidence = confidence
        self.explanation = explanation
        self.reasoning = reasoning or {}

    def __repr__(self):
        return f"Decision(outcome={self.outcome}, confidence={self.confidence}, explanation='{self.explanation}', reasoning={self.reasoning})"


class Engine:
    """
    The main decision engine that coordinates methods and models to produce a decision.
    """
    def __init__(self, methods: Optional[List[Method]] = None):
        self.methods = methods or []

    def add_method(self, method: Method):
        self.methods.append(method)

    def decide(self, context: Dict[str, Any]) -> List[Decision]:
        """
        Executes all registered methods to provide a set of decisions.
        """
        decisions = []
        for method in self.methods:
            result = method.evaluate(context)
            if isinstance(result, Decision):
                decisions.append(result)
            else:
                decisions.append(Decision(outcome=result, reasoning={"method": method.name}))
        return decisions
