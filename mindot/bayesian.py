from typing import List, Dict, Any, Optional
from .core import Method, Decision

class BayesianNetwork(Method):
    """
    Bayesian Networks - Probabilistic inference (simplified).
    Uses a mapping of conditions to probabilities of outcomes.
    """
    def __init__(self, name: str, conditional_probs: Dict[str, Dict[Any, float]]):
        super().__init__(name)
        self.conditional_probs = conditional_probs

    def evaluate(self, context: Dict[str, Any]) -> Decision:
        """
        conditional_probs = {
            "evidence_key": { "outcome_a": 0.8, "outcome_b": 0.2 }
        }
        """
        total_probs = {}
        found_evidence = False

        for key, probs in self.conditional_probs.items():
            if key in context:
                found_evidence = True
                evidence_val = context[key]
                # If we have nested mapping for evidence value
                if isinstance(probs.get(evidence_val), dict):
                    effect = probs[evidence_val]
                else:
                    effect = probs # Use the probs directly if evidence is just presence

                for outcome, p in effect.items():
                    total_probs[outcome] = total_probs.get(outcome, 0.0) + p

        if not found_evidence:
            return Decision(outcome=None, confidence=0.0, explanation="No evidence for Bayesian inference.")

        # Normalize and find max
        best_outcome = max(total_probs, key=total_probs.get)
        confidence = total_probs[best_outcome] / sum(total_probs.values())

        return Decision(
            outcome=best_outcome,
            confidence=confidence,
            explanation=f"Probabilistic inference suggests {best_outcome} with {confidence:.2%} confidence.",
            reasoning={"probabilities": total_probs}
        )
