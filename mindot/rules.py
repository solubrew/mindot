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
from typing import Dict, Any, List, Optional, Callable

# ======================================3rd Party Library Modules=====================================================||

# ======================================Solutions Brewer Library Modules==============================================||
from kahndor import kahndor
from kahndor.logma import Logma
from .mindot import Method, Decision
# ====================================================================================================================||
here = join(dirname(__file__), '')  # ||
log = True
logma = Logma(__name__)

# ====================================================================================================================||
pxcfg = join(here, '_data_', '.yaml')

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
# ====================================================================================================================||

# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||
