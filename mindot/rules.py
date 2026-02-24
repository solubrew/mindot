from typing import Dict, Any, List, Optional, Callable
from .core import Method, Decision

class RuleEngine(Method):
    """
    A simple rule engine integration. Rules can be defined as condition-action pairs.
    """
    def __init__(self, name: str, rules: List[Dict[str, Any]] = None):
        super().__init__(name)
        self.rules = rules or []

    def evaluate(self, context: Dict[str, Any]) -> Decision:
        """
        Rules: [{"condition": Callable(context) -> bool, "outcome": Any, "reason": str}]
        """
        fired_rules = []
        for rule in self.rules:
            condition = rule.get("condition")
            if condition and condition(context):
                fired_rules.append(rule)
        
        if not fired_rules:
            return Decision(outcome=None, confidence=0.0, explanation="No rules fired.")

        # For simplicity, pick the first fired rule
        best_rule = fired_rules[0]
        explanation = best_rule.get("reason", "Rule fired.")
        
        return Decision(
            outcome=best_rule.get("outcome"),
            confidence=1.0, # Rules are absolute
            explanation=explanation,
            reasoning={"fired_rules": [r.get("reason") for r in fired_rules]}
        )
