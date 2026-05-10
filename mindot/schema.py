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
from typing import Dict, Any, Optional

# ======================================3rd Party Library Modules=====================================================||

# ======================================Solutions Brewer Library Modules==============================================||
from kahndor import kahndor
from kahndor.logma import Logma

# ====================================================================================================================||
here = join(dirname(__file__), "")  # ||
log = True
logma = Logma(__name__)

# ====================================================================================================================||
pxcfg = join(here, "_data_", ".yaml")


class Decision:
    """
    Represents a decision result, including the outcome, reasoning, confidence, and explanation.
    """

    def __init__(
        self,
        outcome: Any,
        confidence: float = 1.0,
        explanation: str = "",
        reasoning: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ):
        self.outcome = outcome
        self.confidence = confidence
        self.explanation = explanation
        self.reasoning = reasoning or {}
        self.metadata = metadata or {}

    def to_dict(self) -> Dict[str, Any]:
        """
        Returns a dictionary representation of the decision, suitable for agent memory injection.
        """
        return {
            "outcome": self.outcome,
            "confidence": self.confidence,
            "explanation": self.explanation,
            "reasoning": self.reasoning,
            "metadata": self.metadata,
        }

    def __repr__(self):
        return f"Decision(outcome={self.outcome}, confidence={self.confidence}, explanation='{self.explanation}', reasoning={self.reasoning}, metadata={self.metadata})"


# ====================================================================================================================||

# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||
