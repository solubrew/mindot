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
from typing import List, Dict, Any, Optional

# ======================================3rd Party Library Modules=====================================================||

# ======================================Solutions Brewer Library Modules==============================================||
from kahndor import kahndor
from kahndor.logma import Logma
from .mindot import Decision
# ====================================================================================================================||
here = join(dirname(__file__), '')  # ||
log = True
logma = Logma(__name__)

# ====================================================================================================================||
pxcfg = join(here, '_data_', '.yaml')

class LearningLoop:
    """
    Tracks decisions and outcomes to adjust future logic.
    """
    def __init__(self) -> None:
        self.history: List[Dict[str, Any]] = []

    def record_decision(self, context: Dict[str, Any], decision: Decision) -> int:
        entry: Dict[str, Any] = {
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

    def record_feedback(self, decision_id: int, feedback: Dict[str, Any]) -> bool:
        if 0 <= decision_id < len(self.history):
            self.history[decision_id]["feedback"] = feedback
            return True
        return False

    def get_performance_metrics(self) -> Dict[str, Any]:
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

# ====================================================================================================================||

# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||
