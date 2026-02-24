from typing import Dict, Any
from .core import Method

class SimpleDecisionMethod(Method):
    """
    A decision method that uses its models to evaluate choices.
    """
    def evaluate(self, context: Dict[str, Any]) -> Any:
        # Simple evaluation logic: ask each model for its prediction
        results = []
        target = context.get("target")
        for model in self.models:
            prediction = model.predict(target)
            results.append(prediction)
        
        # Simple consensus: if all models agree, return the prediction, else return a generic 'undecided'
        if results and all(r == results[0] for r in results):
            return results[0]
        return "undecided"
