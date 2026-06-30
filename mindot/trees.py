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
from typing import List, Dict, Any, Optional, Callable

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

class DecisionNode:
    """
    A node in a decision tree.
    """
    def __init__(
        self,
        name: str,
        condition: Optional[Callable[[Dict[str, Any]], bool]] = None,
        outcome: Optional[Any] = None,
        children: Optional[List['DecisionNode']] = None,
        explanation: str = ""
    ) -> None:
        self.name: str = name
        self.condition: Optional[Callable[[Dict[str, Any]], bool]] = condition
        self.outcome: Optional[Any] = outcome
        self.children: List['DecisionNode'] = children or []
        self.explanation: str = explanation

    def evaluate(self, context: Dict[str, Any], path: List[str]) -> Optional[Decision]:
        path.append(self.name)
        
        # If this is a leaf node with an outcome
        if self.outcome is not None:
            return Decision(outcome=self.outcome, explanation=self.explanation, reasoning={"path": list(path)})

        # Try children
        for child in self.children:
            # If child has no condition, it's a direct path (or handle specially)
            # But usually we want to check condition
            if child.condition is None or child.condition(context):
                result = child.evaluate(context, path)
                if result:
                    return result
        
        return None

class DecisionTree(Method):
    """
    Decision Trees - Visual flowchart reasoning.
    """
    def __init__(self, name: str, root: DecisionNode) -> None:
        super().__init__(name)
        self.root: DecisionNode = root

    def evaluate(self, context: Dict[str, Any]) -> Decision:
        path: List[str] = []
        result = self.root.evaluate(context, path)
        if result:
            return result
        return Decision(outcome=None, confidence=0.0, explanation="No path found in decision tree.")
# ====================================================================================================================||

# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||
