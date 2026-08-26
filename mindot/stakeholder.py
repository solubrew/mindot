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
from typing import List, Dict, Any, Optional, Callable
# ======================================3rd Party Library Modules=====================================================||

# ======================================Solutions Brewer Library Modules==============================================||
from kahndor import kahndor
from kahndor.logma import Logma
from .mindot import Method, Decision
# ====================================================================================================================||
here = join(dirname(__file__), '')  # ||
log = True
logma = Logma(__name__)

# ====================================================================================================================||
pxcfg = join(here, '_data_', '.yaml')

class StakeholderApproval(Method):
    """
    Stakeholder Input - Human-in-the-loop approval gates.
    """
    def __init__(
        self,
        name: str,
        stakeholder_name: str,
        base_method: Optional[Method] = None
    ) -> None:
        super().__init__(name)
        self.stakeholder_name: str = stakeholder_name
        self.base_method: Optional[Method] = base_method

    def evaluate(self, context: Dict[str, Any]) -> Decision:
        """
        Check if approval exists in context.
        context['approvals'][stakeholder_name] -> bool/status
        """
        approvals: Dict[str, Any] = context.get("approvals", {})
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
# ====================================================================================================================||

# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||
