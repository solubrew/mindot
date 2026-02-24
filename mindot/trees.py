from typing import List, Dict, Any, Optional, Callable
from .core import Method, Decision

class DecisionNode:
    """
    A node in a decision tree.
    """
    def __init__(self, name: str, 
                 condition: Optional[Callable[[Dict[str, Any]], bool]] = None,
                 outcome: Optional[Any] = None,
                 children: Optional[List['DecisionNode']] = None,
                 explanation: str = ""):
        self.name = name
        self.condition = condition
        self.outcome = outcome
        self.children = children or []
        self.explanation = explanation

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
    def __init__(self, name: str, root: DecisionNode):
        super().__init__(name)
        self.root = root

    def evaluate(self, context: Dict[str, Any]) -> Decision:
        path = []
        result = self.root.evaluate(context, path)
        if result:
            return result
        return Decision(outcome=None, confidence=0.0, explanation="No path found in decision tree.")
