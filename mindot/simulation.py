import random
from typing import Dict, Any, List, Callable
from .core import Method, Decision

class OutcomeSimulator(Method):
    """
    Outcome Simulator: Monte Carlo simulations, scenario modeling, "what-if" analysis.
    """
    def __init__(self, name: str, iterations: int = 1000):
        super().__init__(name)
        self.iterations = iterations

    def evaluate(self, context: Dict[str, Any]) -> Decision:
        """
        Expects context:
        - 'options': List of Dicts
        - 'simulate_fn': Callable that takes (option, context) and returns a simulated score/outcome
        """
        options = context.get("options", [])
        simulate_fn = context.get("simulate_fn")
        
        if not options or not simulate_fn:
            return Decision(outcome=None, confidence=0.0, explanation="Missing options or simulate_fn.")

        results = {}
        for option in options:
            option_name = option.get("name", str(option))
            sim_scores = []
            for _ in range(self.iterations):
                sim_scores.append(simulate_fn(option, context))
            
            avg_score = sum(sim_scores) / len(sim_scores)
            success_rate = sum(1 for s in sim_scores if s > 0) / len(sim_scores)
            results[option_name] = {
                "avg_score": avg_score,
                "success_rate": success_rate,
                "option": option
            }

        # Pick option with highest average score
        best_option_name = max(results, key=lambda k: results[k]["avg_score"])
        best_data = results[best_option_name]
        
        explanation = f"Best simulated option is {best_option_name} with an average score of {best_data['avg_score']:.2f}."
        reasoning = {"sim_results": results}
        
        return Decision(
            outcome=best_data["option"],
            confidence=best_data["success_rate"],
            explanation=explanation,
            reasoning=reasoning
        )
