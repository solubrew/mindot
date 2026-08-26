# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||
"""
---
<(META)>:
    docid:
    name:
    description: >
        Decision Classes for MindOT.
        Canonical classes for decision-making: context, options, results, tracking, types, and criteria.
        Built on top of working MindOT engines (MLMethod, MetrologicMethod, OptionWeigher).
    version: 0.1.0
    authority: filesystem
    security: seclvl2
    <(WT)>: -32
"""
# -*- coding: utf-8 -*-
# ======================================Standard Library Modules======================================================||
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional

# ======================================3rd Party Library Modules======================================================||

# ======================================Solutions Brewer Library Modules==============================================||
from kahndor.logma import Logma
from mindot.mindot import Decision as _MindOTDecision
from mindot.mindot import DecisionCriterion as _MindOTDecisionCriterion

# ====================================================================================================================||
logma = Logma(__name__)


# ====================================================================================================================||
# DecisionType — Enum of decision categories
# ====================================================================================================================||


class DecisionType(Enum):
    """Categories of decisions."""

    BINARY = "binary"
    MULTI_OPTION = "multi_option"
    WEIGHTED = "weighted"
    SEQUENTIAL = "sequential"
    ADAPTIVE = "adaptive"

    def __repr__(self) -> str:
        return f"DecisionType.{self.name}"


# ====================================================================================================================||
# DecisionCriterion — Re-export from mindot.mindot (canonical home, functional)
# ====================================================================================================================||

DecisionCriterion = _MindOTDecisionCriterion


# ====================================================================================================================||
# DecisionOption — Wraps a candidate option with scoring from engines
# ====================================================================================================================||


@dataclass
class DecisionOption:
    """
    A candidate option within a decision context.
    Holds the option identifier, description, and computed scores
    from ML and/or Metrologic engines.
    """

    id: str
    name: str = ""
    description: str = ""
    ml_score: float = 0.0        # Score from MLMethod (0-1)
    trend_score: float = 0.0     # Score from MetrologicMethod (-1 to 1)
    criterion_scores: Dict[str, float] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)

    @property
    def combined_score(self) -> float:
        """Normalised combined score for ranking (0-1)."""
        ml = max(self.ml_score, 0.0)
        trend = (self.trend_score + 1.0) / 2.0   # normalise -1..1 → 0..1
        return (ml + trend) / 2.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "ml_score": self.ml_score,
            "trend_score": self.trend_score,
            "combined_score": self.combined_score,
            "criterion_scores": self.criterion_scores,
            "metadata": self.metadata,
        }

    def __repr__(self) -> str:
        return f"DecisionOption(id={self.id!r}, combined={self.combined_score:.3f})"


# ====================================================================================================================||
# DecisionContext — Composes Method + tree/simulation state
# ====================================================================================================================||


@dataclass
class DecisionContext:
    """
    The full context surrounding a decision: task description,
    available options, criteria weights, and optional engine state.
    """

    task: str = ""
    options: List[DecisionOption] = field(default_factory=list)
    criteria: List[DecisionCriterion] = field(default_factory=list)
    decision_type: DecisionType = DecisionType.MULTI_OPTION
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: Optional[datetime] = None

    def __post_init__(self) -> None:
        if self.timestamp is None:
            self.timestamp = datetime.utcnow()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "task": self.task,
            "options": [o.to_dict() for o in self.options],
            "criteria": [
                {"id": c.id, "name": c.name, "weight": c.weight, "description": c.description}
                for c in self.criteria
            ],
            "decision_type": self.decision_type.value,
            "metadata": self.metadata,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "DecisionContext":
        """Reconstruct from a plain dict (e.g. from memory/graph)."""
        options = [
            DecisionOption(
                id=o.get("id", str(i)),
                name=o.get("name", ""),
                description=o.get("description", ""),
                ml_score=o.get("ml_score", 0.0),
                trend_score=o.get("trend_score", 0.0),
                criterion_scores=o.get("criterion_scores", {}),
                metadata=o.get("metadata", {}),
            )
            for i, o in enumerate(data.get("options", []))
        ]
        criteria = [
            DecisionCriterion(
                id=c.get("id", ""),
                name=c.get("name", ""),
                description=c.get("description", ""),
                weight=c.get("weight", 1.0),
            )
            for c in data.get("criteria", [])
        ]
        dt_val = data.get("decision_type", "multi_option")
        try:
            d_type = DecisionType(dt_val) if isinstance(dt_val, str) else DecisionType.MULTI_OPTION
        except ValueError:
            d_type = DecisionType.MULTI_OPTION
        return cls(
            task=data.get("task", ""),
            options=options,
            criteria=criteria,
            decision_type=d_type,
            metadata=data.get("metadata", {}),
        )

    def __repr__(self) -> str:
        return f"DecisionContext(task={self.task!r}, options={len(self.options)}, type={self.decision_type.name})"


# ====================================================================================================================||
# DecisionResult — Aggregates scores + reasoning trace
# ====================================================================================================================||


@dataclass
class DecisionResult:
    """
    The outcome of a decision: chosen option(s), scores,
    confidence, and a full reasoning trace.
    """

    chosen_option: DecisionOption
    all_options: List[DecisionOption] = field(default_factory=list)
    confidence: float = 0.0
    reasoning: List[str] = field(default_factory=list)
    method_used: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: Optional[datetime] = None

    def __post_init__(self) -> None:
        if self.timestamp is None:
            self.timestamp = datetime.utcnow()
        if not self.all_options and self.chosen_option is not None:
            self.all_options = [self.chosen_option]

    @property
    def ranked_options(self) -> List[DecisionOption]:
        """Options sorted by combined_score descending."""
        return sorted(self.all_options, key=lambda o: o.combined_score, reverse=True)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "chosen_option": self.chosen_option.to_dict() if self.chosen_option else None,
            "all_options": [o.to_dict() for o in self.all_options],
            "ranked_options": [o.to_dict() for o in self.ranked_options],
            "confidence": self.confidence,
            "reasoning": self.reasoning,
            "method_used": self.method_used,
            "metadata": self.metadata,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
        }

    def to_mindot_decision(self) -> _MindOTDecision:
        """Convert to the canonical MindOT Decision for engine compatibility."""
        return _MindOTDecision(
            outcome=self.chosen_option.id if self.chosen_option else None,
            confidence=self.confidence,
            explanation="; ".join(self.reasoning[:3]) if self.reasoning else "",
            reasoning={
                "method": self.method_used,
                "reasoning": self.reasoning,
                "all_options": [o.id for o in self.all_options],
            },
            metadata=self.metadata,
        )

    def __repr__(self) -> str:
        chosen = self.chosen_option.id if self.chosen_option else None
        return f"DecisionResult(chosen={chosen!r}, confidence={self.confidence:.3f})"


# ====================================================================================================================||
# DecisionTracking — Logs decision history via kahndor.logma
# ====================================================================================================================||


class DecisionTracking:
    """
    Maintains a rolling history of decisions and results.
    Uses kahndor.logma to emit structured log events so
    decision trajectories can be replayed or audited.
    """

    def __init__(self, max_history: int = 100) -> None:
        self._history: List[DecisionResult] = []
        self._max_history = max_history

    def record(self, result: DecisionResult) -> None:
        """Log and store a decision result."""
        logma.info(
            "decision_recorded",
            chosen=result.chosen_option.id if result.chosen_option else None,
            confidence=result.confidence,
            method=result.method_used,
            reasoning=result.reasoning,
            timestamp=result.timestamp.isoformat() if result.timestamp else None,
        )
        self._history.append(result)
        # Trim oldest when over limit
        if len(self._history) > self._max_history:
            self._history.pop(0)

    def get_history(self, limit: Optional[int] = None) -> List[DecisionResult]:
        """Return decision history, most recent first."""
        hist = list(reversed(self._history))
        if limit is not None:
            return hist[:limit]
        return hist

    def last_result(self) -> Optional[DecisionResult]:
        """Return the most recent result, or None."""
        return self._history[-1] if self._history else None

    def search(
        self,
        chosen_id: Optional[str] = None,
        method: Optional[str] = None,
        min_confidence: float = 0.0,
    ) -> List[DecisionResult]:
        """Filter history by criteria."""
        results = []
        for r in self._history:
            if chosen_id is not None and (not r.chosen_option or r.chosen_option.id != chosen_id):
                continue
            if method is not None and r.method_used != method:
                continue
            if r.confidence < min_confidence:
                continue
            results.append(r)
        return results

    def clear(self) -> None:
        """Wipe history."""
        self._history.clear()
        logma.info("decision_tracking_cleared")

    def __len__(self) -> int:
        return len(self._history)

    def __repr__(self) -> str:
        return f"DecisionTracking(history={len(self._history)}, max={self._max_history})"


# ====================================================================================================================||
# Decision — Canonical class (imported from mindot.py); re-exported here for convenience
# ====================================================================================================================||

#: The canonical Decision class lives in mindot.mindot (Phase 1).
#: Re-exported so consumers of decisions.py get it without a second import.
Decision = _MindOTDecision


# ====================================================================================================================||
# Public API
# ====================================================================================================================||

__all__ = [
    "Decision",            # canonical, from mindot.mindot
    "DecisionContext",     # dataclass — context composition
    "DecisionOption",      # dataclass — scored option
    "DecisionResult",      # dataclass — outcome + trace
    "DecisionTracking",    # history logger via logma
    "DecisionType",        # Enum
    "DecisionCriterion",   # criterion with condition/evaluate/weight
]


# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||
