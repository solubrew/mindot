from typing import List, Dict, Any, Optional
import random
from .core import Method, Decision

class ABTest(Method):
    """
    A/B Testing Framework - Test decisions in parallel.
    Randomly assigns a decision method to evaluate a request.
    """
    def __init__(self, name: str, methods: List[Method], weights: Optional[List[float]] = None):
        super().__init__(name, models=[]) # Models not used directly here
        self.test_methods = methods
        self.weights = weights or [1.0] * len(methods)

    def evaluate(self, context: Dict[str, Any]) -> Decision:
        method = random.choices(self.test_methods, weights=self.weights, k=1)[0]
        result = method.evaluate(context)
        
        # Wrap result to show it was an A/B test
        if isinstance(result, Decision):
            result.reasoning["ab_test_method"] = method.name
            return result
        else:
            return Decision(outcome=result, explanation=f"A/B Test using method: {method.name}", reasoning={"ab_test_method": method.name})
