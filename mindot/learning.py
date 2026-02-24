from typing import Dict, Any, List, Optional
from .core import Decision

class LearningLoop:
    """
    Tracks decisions and outcomes to adjust future logic.
    """
    def __init__(self):
        self.history = []

    def record_decision(self, context: Dict[str, Any], decision: Decision):
        entry = {
            "context": context,
            "decision": {
                "outcome": decision.outcome,
                "confidence": decision.confidence,
                "explanation": decision.explanation,
                "reasoning": decision.reasoning
            },
            "feedback": None
        }
        self.history.append(entry)
        return len(self.history) - 1

    def record_feedback(self, decision_id: int, feedback: Dict[str, Any]):
        if 0 <= decision_id < len(self.history):
            self.history[decision_id]["feedback"] = feedback
            return True
        return False

    def get_performance_metrics(self):
        completed = [h for h in self.history if h["feedback"] is not None]
        if not completed:
            return {"status": "No data"}
        
        # Simple accuracy check if feedback has 'success' (bool)
        successful = [h for h in completed if h["feedback"].get("success") is True]
        accuracy = len(successful) / len(completed)
        return {
            "total": len(completed),
            "successful": len(successful),
            "accuracy": accuracy
        }
