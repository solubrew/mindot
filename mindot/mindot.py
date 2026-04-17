# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||
"""
---
<(META)>:
	docid:
	name:
	description: >
	version: 0.0.0.0.0.0
	authority: filesystem
	security: seclvl2
	<(WT)>: -32
"""
# -*- coding: utf-8 -*
# ======================================Standard Library Modules======================================================||
from os.path import abspath, dirname, join
import datetime as dt
# ======================================3rd Party Library Modules=====================================================||

# ======================================Solutions Brewer Library Modules==============================================||
from kahndor import kahndor
from kahndor.logma import Logma

# ====================================================================================================================||
here = join(dirname(__file__), '')  # ||
log = True
logma = Logma(__name__)

# ====================================================================================================================||
pxcfg = join(here, '_data_', '.yaml')

"""
Mind of Theseus (MindOT) Core Components.
"""
from typing import List, Dict, Any, Optional, Callable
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

    def __init__(self, outcome: Any, confidence: float = 1.0, explanation: str = "",
                 reasoning: Optional[Dict[str, Any]] = None, metadata: Optional[Dict[str, Any]] = None):
        self.outcome = outcome
        self.confidence = confidence
        self.explanation = explanation
        self.reasoning = reasoning or {}
        self.metadata = metadata or {}

    def to_dict(self) -> Dict[str, Any]:
        """
        Returns a dictionary representation of the decision, suitable for agent memory injection.
        """
        return {
            "outcome": self.outcome,
            "confidence": self.confidence,
            "explanation": self.explanation,
            "reasoning": self.reasoning,
            "metadata": self.metadata
        }

    def __repr__(self):
        return f"Decision(outcome={self.outcome}, confidence={self.confidence}, explanation='{self.explanation}', reasoning={self.reasoning}, metadata={self.metadata})"


class Engine:
    """
    The main decision engine that coordinates methods and models to produce a decision.
    """

    def __init__(self, methods: Optional[List[Method]] = None):
        self.methods = methods or []
        self._last_context: Dict[str, Any] = {}
        self._on_reevaluation_callbacks: List[Callable] = []

    def on_reevaluation(self, callback: Callable):
        """
        Register a callback to be triggered when a re-evaluation occurs.
        """
        self._on_reevaluation_callbacks.append(callback)

    def add_method(self, method: Method):
        self.methods.append(method)

    def reevaluate(self, new_context_update: Optional[Dict[str, Any]] = None) -> List[Decision]:
        """
        Triggers a re-evaluation using the last context merged with any updates.
        """
        if new_context_update:
            self._last_context.update(new_context_update)

        decisions = self.decide(self._last_context)

        for callback in self._on_reevaluation_callbacks:
            callback(decisions)

        return decisions

    def decide(self, context: Dict[str, Any]) -> List[Decision]:
        """
        Executes all registered methods to provide a set of decisions.
        """
        self._last_context = context.copy()
        decisions = []
        for method in self.methods:
            result = method.evaluate(context)
            if isinstance(result, Decision):
                decisions.append(result)
            else:
                decisions.append(Decision(outcome=result, reasoning={"method": method.name}))
        return decisions

# ====================================================================================================================||

# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||
