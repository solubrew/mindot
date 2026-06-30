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
# -*- coding: utf-8 -*-
# ======================================Standard Library Modules======================================================||
from os.path import abspath, dirname, join
import datetime as dt
from typing import List, Dict, Any, Optional

# ======================================3rd Party Library Modules=====================================================||
import numpy as np
import pandas as pd

# ======================================Solutions Brewer Library Modules==============================================||
from kahndor import kahndor
from kahndor.logma import Logma
from mindot.decisions import DecisionCriterion
from mindot.mindot import Decision
from mindot.learning import LearningLoop

# ====================================================================================================================||
here = join(dirname(__file__), '')  # ||
log = True
logma = Logma(__name__)

# ====================================================================================================================||
pxcfg = join(here, '_data_', 'bayesian.yaml')


class BayesianNetwork(DecisionCriterion):
    """
    Bayesian Networks - Probabilistic inference (simplified).
    Uses a mapping of conditions to probabilities of outcomes.
    """

    def __init__(
        self,
        name: str,
        conditional_probs: Dict[str, Dict[Any, float]],
    ) -> None:
        super().__init__(id=name, description="Bayesian Network")
        self.conditional_probs = conditional_probs

    def evaluate(self, context: Dict[str, Any]) -> Decision:
        """
        conditional_probs = {
            "evidence_key": { "outcome_a": 0.8, "outcome_b": 0.2 }
        }
        """
        total_probs: Dict[str, float] = {}
        found_evidence = False

        for key, probs in self.conditional_probs.items():
            if key in context:
                found_evidence = True
                evidence_val = context[key]
                if isinstance(probs.get(evidence_val), dict):
                    effect = probs[evidence_val]
                else:
                    effect = probs

                for outcome, p in effect.items():
                    total_probs[outcome] = total_probs.get(outcome, 0.0) + p

        if not found_evidence:
            return Decision(
                outcome=None,
                confidence=0.0,
                explanation="No evidence for Bayesian inference.",
            )

        best_outcome = max(total_probs, key=total_probs.get)
        confidence = total_probs[best_outcome] / sum(total_probs.values())

        return Decision(
            outcome=best_outcome,
            confidence=confidence,
            explanation=f"Probabilistic inference suggests {best_outcome} with {confidence:.2%} confidence.",
            reasoning={"probabilities": total_probs},
        )


class OptionWeigher(DecisionCriterion):
    """
    Multi-criteria decision analysis (MCDA) - weighted scoring across dimensions.
    """

    def __init__(
        self,
        name: str,
        criteria_weights: Dict[str, float],
        learning_loop: Optional[LearningLoop] = None,
    ) -> None:
        super().__init__(id=name, description="Option Weigher")
        self.criteria_weights = criteria_weights
        self.learning_loop = learning_loop

    def _get_adjusted_weights(self) -> Dict[str, float]:
        """
        Adjust criteria weights based on past success/failure from LearningLoop.
        """
        if not self.learning_loop:
            return self.criteria_weights

        metrics = self.learning_loop.get_performance_metrics()
        if metrics.get("status") == "No data":
            return self.criteria_weights

        adjusted_weights = self.criteria_weights.copy()

        completed = [h for h in self.learning_loop.history if h["feedback"] is not None]
        if len(completed) < 5:
            return adjusted_weights

        for criterion in adjusted_weights:
            success_values: List[float] = []
            failure_values: List[float] = []
            for entry in completed:
                success = entry["feedback"].get("success", False)
                outcome = entry["decision"].get("outcome")
                if isinstance(outcome, dict):
                    val = outcome.get(criterion, 0.0)
                    if success:
                        success_values.append(val)
                    else:
                        failure_values.append(val)

            if success_values and failure_values:
                avg_success_val = sum(success_values) / len(success_values)
                avg_failure_val = sum(failure_values) / len(failure_values)

                if avg_success_val > avg_failure_val:
                    adjusted_weights[criterion] *= 1.1
                elif avg_success_val < avg_failure_val:
                    adjusted_weights[criterion] *= 0.9

        return adjusted_weights

    def evaluate(self, context: Dict[str, Any]) -> Decision:
        """
        Expects context to have 'options', where each option is a dict of criteria values.
        """
        options = context.get("options", [])
        if not options:
            return Decision(outcome=None, confidence=0.0, explanation="No options provided.")

        weights = self._get_adjusted_weights()

        scores: List[tuple[Dict[str, Any], float]] = []
        for option in options:
            score = 0.0
            for criterion, weight in weights.items():
                value = option.get(criterion, 0.0)
                score += value * weight
            scores.append((option, score))

        scores.sort(key=lambda x: x[1], reverse=True)
        best_option, best_score = scores[0]

        explanation = f"Selected {best_option.get('name', 'unknown')} with a score of {best_score:.2f}."
        reasoning = {"scores": {opt.get("name", "unknown"): s for opt, s in scores}, "applied_weights": weights}

        avg_score = sum(s for _, s in scores) / len(scores) if scores else 0
        confidence = (best_score / avg_score) - 1.0 if avg_score > 0 else 1.0
        confidence = min(max(confidence, 0.0), 1.0)

        return Decision(
            outcome=best_option,
            confidence=confidence,
            explanation=explanation,
            reasoning=reasoning,
            metadata={"using_experience_weights": self.learning_loop is not None},
        )


# ====================================================================================================================||

# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||
