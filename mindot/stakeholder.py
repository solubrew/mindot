from typing import List, Dict, Any, Optional, Callable
from .core import Method, Decision

class StakeholderApproval(Method):
    """
    Stakeholder Input - Human-in-the-loop approval gates.
    """
    def __init__(self, name: str, stakeholder_name: str, base_method: Optional[Method] = None):
        super().__init__(name)
        self.stakeholder_name = stakeholder_name
        self.base_method = base_method

    def evaluate(self, context: Dict[str, Any]) -> Decision:
        """
        Check if approval exists in context.
        context['approvals'][stakeholder_name] -> bool/status
        """
        approvals = context.get("approvals", {})
        approval_status = approvals.get(self.stakeholder_name)

        if approval_status is True:
            # If approved, proceed with base_method or return success
            if self.base_method:
                return self.base_method.evaluate(context)
            return Decision(outcome="approved", explanation=f"Approved by {self.stakeholder_name}.")
        
        elif approval_status is False:
            return Decision(outcome="rejected", explanation=f"Rejected by {self.stakeholder_name}.")
        
        else:
            return Decision(outcome="pending", explanation=f"Waiting for approval from {self.stakeholder_name}.")
