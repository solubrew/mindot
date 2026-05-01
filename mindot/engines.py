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
from typing import Dict

# ======================================3rd Party Library Modules=====================================================||

# ======================================Solutions Brewer Library Modules==============================================||
from kahndor import kahndor
from kahndor.logma import Logma

# ====================================================================================================================||
here = join(dirname(__file__), "")  # ||
log = True
logma = Logma(__name__)

# ====================================================================================================================||
pxcfg = join(here, "_data_", ".yaml")


class Decision:
    """
    Represents a decision result, including the outcome, reasoning, confidence, and explanation.
    """

    def __init__(
        self,
        outcome: Any,
        confidence: float = 1.0,
        explanation: str = "",
        reasoning: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ):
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
            "metadata": self.metadata,
        }

    def __repr__(self):
        return f"Decision(outcome={self.outcome}, confidence={self.confidence}, explanation='{self.explanation}', reasoning={self.reasoning}, metadata={self.metadata})"


class DecisionEngine(object):
    """"""

    def __init__(self, cfg=None):
        """"""
        self.config = kahndor.Instruct(pxcfg).select("").override(cfg)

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

    def _store(self):
        """Store Decision information in database or file for scoring overtime"""


class DecisionRouterEngine(DecisionEngine):
    """Use context and history to decide which decision engine to use"""

    def __init__(self, cfg=None):
        """"""
        self.config.override(kahndor.Instruct(pxcfg).select("DecisionRouterEngine").override(cfg))
        self.criteria = []
        self.options = self.config.get("options")

    def evaluate(self, context: Dict[str, Any]) -> Decision:
        """
        Evaluates the decision based on the provided context.
        """
        score = {}
        for criterion in self.criteria:
            if self._check_criterion(criterion, context):
                score[criterion.id] = criterion.evaluate(context)
        decision = self._evaluate(score, self.options)
        return Decision(decision, confidence=0.1, explanation="DecisionRouterEngine")

    def initialize_criteria(self, criteria: List[DecisionCriteria]):
        """"""
        self.criteria = criteria

    def set_options(self, options: Dict[str, DecisionEngine] = None):
        """
        Sets options for the decision router engine.
        """
        self.options = options or self.config.get("options")

    def _check_criterion(self, DecisionCriteria, context: Dict[str, Any]):
        """"""
        return DecisionCriteria.check_condition(context)

    def _evaluate(self, score: Dict[str, float], options: Dict[str, DecisionEngine]) -> Decision:
        """"""
        score = {}
        for engine_name, engine in options.items():
            for param, value in score.items():
                if getattr(engine, param, None) is None:
                    continue
                if getattr(engine, param) >= value:
                    score[engine_name] += 1


# ====================================================================================================================||

# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||
