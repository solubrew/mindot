from typing import Dict, Any, List
from .core import Method, Decision

class OptionWeigher(Method):
    """
    Multi-criteria decision analysis (MCDA) - weighted scoring across dimensions.
    """
    def __init__(self, name: str, criteria_weights: Dict[str, float]):
        super().__init__(name)
        self.criteria_weights = criteria_weights

    def evaluate(self, context: Dict[str, Any]) -> Decision:
        """
        Expects context to have 'options', where each option is a dict of criteria values.
        Example:
        context = {
            "options": [
                {"name": "A", "cost": 10, "quality": 8},
                {"name": "B", "cost": 5, "quality": 6}
            ]
        }
        """
        options = context.get("options", [])
        if not options:
            return Decision(outcome=None, confidence=0.0, explanation="No options provided.")

        scores = []
        for option in options:
            score = 0.0
            for criterion, weight in self.criteria_weights.items():
                value = option.get(criterion, 0.0)
                score += value * weight
            scores.append((option, score))

        # Sort by score descending
        scores.sort(key=lambda x: x[1], reverse=True)
        best_option, best_score = scores[0]
        
        explanation = f"Selected {best_option.get('name', 'unknown')} with a score of {best_score:.2f}."
        reasoning = {"scores": {opt.get('name', 'unknown'): s for opt, s in scores}}
        
        # Simple confidence: how much better is the best than the average
        avg_score = sum(s for _, s in scores) / len(scores) if scores else 0
        confidence = (best_score / avg_score) - 1.0 if avg_score > 0 else 1.0
        confidence = min(max(confidence, 0.0), 1.0) # Clamp between 0 and 1

        return Decision(outcome=best_option, confidence=confidence, explanation=explanation, reasoning=reasoning)
