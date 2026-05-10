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
from enum import Enum
from typing import Dict, Any, List, Optional
from datetime import datetime

# ======================================3rd Party Library Modules=====================================================||
from pydantic import BaseModel, Field

# ======================================Solutions Brewer Library Modules==============================================||
from kahndor import kahndor
from kahndor.logma import Logma

# ====================================================================================================================||
here = join(dirname(__file__), "")  # ||
log = True
logma = Logma(__name__)

# ====================================================================================================================||
pxcfg = join(here, "_data_", ".yaml")


class DecisionType(str, Enum):
    """Types of decisions that can be made in workflows."""

    ROUTE = "route"  # Dynamic step selection
    ERROR_RECOVERY = "error_recovery"  # Error handling strategies
    PARAMETER_OPTIMIZATION = "parameter_optimization"  # Auto-tune parameters
    EXECUTION_MODE = "execution_mode"  # Choose execution mode
    RESOURCE_ALLOCATION = "resource_allocation"  # Resource assignment
    AGENT_ASSIGNMENT = "agent_assignment"  # Agent-task matching


class DecisionCriterion(BaseModel):
    """A criterion for evaluating decision options."""

    name: str
    weight: float = 1.0  # Importance weight (can be negative for costs)
    description: Optional[str] = None


class DecisionOption(BaseModel):
    """An option that can be chosen."""

    id: str
    name: str
    value: Any  # The actual value/option
    metadata: Dict[str, Any] = Field(default_factory=dict)


class Decision(BaseModel):
    """A decision made in a workflow."""

    type: DecisionType
    options: List[Dict[str, Any]]
    criteria: List[DecisionCriterion]
    selected_option: Optional[Dict[str, Any]] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class DecisionContext(BaseModel):
    """
    Context information for a decision.

    This includes all relevant information about the workflow,
    current step, and execution state that should influence
    the decision-making process.
    """

    decision_type: DecisionType
    workflow_name: str
    step_id: Optional[str] = None  # Step where decision is being made
    step_name: Optional[str] = None
    execution_id: Optional[str] = None
    criteria: List[DecisionCriterion] = Field(default_factory=list)
    options: List[DecisionOption] = Field(default_factory=list)
    context_data: Dict[str, Any] = Field(default_factory=dict)
    metadata: Dict[str, Any] = Field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for MindOT."""
        return {
            "decision_type": self.decision_type.value,
            "workflow_name": self.workflow_name,
            "step_id": self.step_id,
            "step_name": self.step_name,
            "execution_id": self.execution_id,
            "criteria": [{"name": c.name, "weight": c.weight, "description": c.description} for c in self.criteria],
            "options": [{"id": o.id, "name": o.name, "value": o.value, "metadata": o.metadata} for o in self.options],
            "context": self.context_data,
            "metadata": self.metadata,
        }


class DecisionPointConfig(BaseModel):
    """Configuration for a single decision point in a workflow."""

    step_id: str
    decision_type: DecisionType
    trigger: str = "on_start"  # on_start, on_success, on_failure, on_complete
    enabled: bool = True
    criteria: List[Dict[str, Any]] = Field(default_factory=list)
    options: List[Dict[str, Any]] = Field(default_factory=list)
    confidence_threshold: float = 0.5  # Minimum confidence to accept decision
    metadata: Dict[str, Any] = Field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "step_id": self.step_id,
            "decision_type": self.decision_type.value,
            "trigger": self.trigger,
            "enabled": self.enabled,
            "criteria": self.criteria,
            "options": self.options,
            "confidence_threshold": self.confidence_threshold,
            "metadata": self.metadata,
        }


class DecisionRequest(BaseModel):
    """
    A request to make a decision.

    This is the input to the decision-making process.
    """

    decision_context: DecisionContext
    request_id: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    def generate_request_id(self) -> str:
        """Generate a unique request ID."""
        if not self.request_id:
            self.request_id = (
                f"{self.decision_context.workflow_name}_"
                f"{self.decision_context.decision_type.value}_"
                f"{self.timestamp.timestamp()}"
            )
        return self.request_id


class DecisionResult(BaseModel):
    """
    Result of a decision made by MindOT.

    This includes the chosen option, confidence, and explanation.
    """

    decision_type: DecisionType
    chosen_option: DecisionOption
    confidence: float = 0.0  # 0.0 to 1.0
    explanation: str = ""
    reasoning: Dict[str, Any] = Field(default_factory=dict)
    request_id: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = Field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "decision_type": self.decision_type.value,
            "chosen_option": {
                "id": self.chosen_option.id,
                "name": self.chosen_option.name,
                "value": self.chosen_option.value,
                "metadata": self.chosen_option.metadata,
            },
            "confidence": self.confidence,
            "explanation": self.explanation,
            "reasoning": self.reasoning,
            "request_id": self.request_id,
            "timestamp": self.timestamp.isoformat(),
            "metadata": self.metadata,
        }


class DecisionTracking(BaseModel):
    """
    Tracking information for decisions made during workflow execution.

    This enables learning and analytics on decision outcomes.
    """

    decision_result: DecisionResult
    execution_success: bool = False
    feedback: Optional[Dict[str, Any]] = None
    execution_time: float = 0.0  # Time in seconds
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "decision": self.decision_result.to_dict(),
            "execution_success": self.execution_success,
            "feedback": self.feedback,
            "execution_time": self.execution_time,
            "timestamp": self.timestamp.isoformat(),
        }


class WorkflowDecisionConfig(BaseModel):
    """
    Decision configuration for a workflow.

    This defines where and how MindOT should make decisions
    during workflow execution.
    """

    enabled: bool = False  # Enable/disable decision-making for this workflow
    decisions: List[DecisionPointConfig] = Field(default_factory=list)
    global_criteria: List[Dict[str, Any]] = Field(default_factory=list)
    confidence_threshold: float = 0.5  # Default confidence threshold
    metadata: Dict[str, Any] = Field(default_factory=dict)

    def get_decision_config(self, step_id: str) -> Optional[DecisionPointConfig]:
        """Get decision configuration for a specific step."""
        for decision in self.decisions:
            if decision.step_id == step_id:
                return decision
        return None

    def get_decisions_by_type(self, decision_type: DecisionType) -> List[DecisionPointConfig]:
        """Get all decisions of a specific type."""
        return [d for d in self.decisions if d.decision_type == decision_type]

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "enabled": self.enabled,
            "decisions": [d.to_dict() for d in self.decisions],
            "global_criteria": self.global_criteria,
            "confidence_threshold": self.confidence_threshold,
            "metadata": self.metadata,
        }


class WorkflowDecisionHistory(BaseModel):
    """
    History of all decisions made during a workflow execution.

    This is attached to workflow executions for analysis.
    """

    workflow_name: str
    execution_id: str
    decisions: List[DecisionTracking] = Field(default_factory=list)
    total_decisions: int = 0
    successful_decisions: int = 0

    def add_decision(self, tracking: DecisionTracking) -> None:
        """Add a decision to the history."""
        self.decisions.append(tracking)
        self.total_decisions += 1
        if tracking.execution_success:
            self.successful_decisions += 1

    def get_success_rate(self) -> float:
        """Calculate decision success rate."""
        if self.total_decisions == 0:
            return 0.0
        return (self.successful_decisions / self.total_decisions) * 100

    def get_decisions_by_type(self, decision_type: DecisionType) -> List[DecisionTracking]:
        """Get all decisions of a specific type."""
        return [d for d in self.decisions if d.decision_result.decision_type == decision_type]

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "workflow_name": self.workflow_name,
            "execution_id": self.execution_id,
            "decisions": [d.to_dict() for d in self.decisions],
            "total_decisions": self.total_decisions,
            "successful_decisions": self.successful_decisions,
            "success_rate": self.get_success_rate(),
        }


# ====================================================================================================================||

# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||
