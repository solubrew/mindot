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
from typing import Dict, Any, List, Optional
# ======================================3rd Party Library Modules=====================================================||

# ======================================Solutions Brewer Library Modules==============================================||
from kahndor import kahndor
from kahndor.logma import Logma
from .mindot import Method, Decision
from .learning import LearningLoop
# ====================================================================================================================||
here = join(dirname(__file__), '')  # ||
log = True
logma = Logma(__name__)

# ====================================================================================================================||
pxcfg = join(here, '_data_', '.yaml')

class OptionWeigher(Method):
    """
    Multi-criteria decision analysis (MCDA) - weighted scoring across dimensions.
    """
    def __init__(self, name: str, criteria_weights: Dict[str, float], learning_loop: Optional[LearningLoop] = None):
        super().__init__(name)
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

        # Simple adjustment: boost weights if overall accuracy is high, 
        # but the request asks for "past success/failure rates from the Experience module 
        # to weight the criteria". 
        # We'll assume the Experience module (LearningLoop) can provide success rates per criterion 
        # if it were more complex. For now, we'll implement a mechanism that looks at 
        # history to see which criteria correlate with success.
        
        adjusted_weights = self.criteria_weights.copy()
        
        # Analyze history to find correlation between criterion values and success
        completed = [h for h in self.learning_loop.history if h["feedback"] is not None]
        if len(completed) < 5: # Need some data to adjust
            return adjusted_weights

        for criterion in adjusted_weights:
            # Check how this criterion's value in the chosen outcome relates to success
            success_values = []
            failure_values = []
            for entry in completed:
                success = entry["feedback"].get("success", False)
                # This is a bit complex because we need to know what the value was for the chosen option
                # Assuming the outcome was the option dict itself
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
                
                # If higher values of this criterion lead to more success, increase weight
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
        
        scores = []
        for option in options:
            score = 0.0
            for criterion, weight in weights.items():
                value = option.get(criterion, 0.0)
                score += value * weight
            scores.append((option, score))

        # Sort by score descending
        scores.sort(key=lambda x: x[1], reverse=True)
        best_option, best_score = scores[0]
        
        explanation = f"Selected {best_option.get('name', 'unknown')} with a score of {best_score:.2f}."
        reasoning = {
            "scores": {opt.get('name', 'unknown'): s for opt, s in scores},
            "applied_weights": weights
        }
        
        # Simple confidence: how much better is the best than the average
        avg_score = sum(s for _, s in scores) / len(scores) if scores else 0
        confidence = (best_score / avg_score) - 1.0 if avg_score > 0 else 1.0
        confidence = min(max(confidence, 0.0), 1.0) # Clamp between 0 and 1

        return Decision(
            outcome=best_option, 
            confidence=confidence, 
            explanation=explanation, 
            reasoning=reasoning,
            metadata={"using_experience_weights": self.learning_loop is not None}
        )
# ====================================================================================================================||

# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||
