# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||
"""
---
<(META)>:
    docid:
    name:
    description: >
        Mind of Theseus (MindOT) Core Components.
    version: 0.0.0.0.0.0
    authority: filesystem
    security: seclvl2
    <(WT)>: -32
"""

# -*- coding: utf-8 -*
# ======================================Standard Library Modules======================================================||
from os.path import abspath, dirname, join
import datetime as dt
from typing import List, Dict, Any, Optional, Callable

# ======================================3rd Party Library Modules=====================================================||

# ======================================Solutions Brewer Library Modules==============================================||
from kahndor import kahndor
from kahndor.logma import Logma
from mindot.models import Method, Decision, Model
from mindot.engines import DecisionEngine, DecisionRouterEngine

# ====================================================================================================================||
here = join(dirname(__file__), "")  # ||
log = True
logma = Logma(__name__)

# ====================================================================================================================||
pxcfg = join(here, "_data_", "mindot.yaml")


class MindOT(object):
    """
    Decision Engine Manager.
    """

    def __init__(self, methods: Optional[List[Method]] = None, cfg: Optional[Dict[str, Any]] = None):
        """"""
        self.config = kahndor.Instruct(pxcfg).select("MindOT").override(cfg)
        self.methods = methods or []
        self._last_context: Dict[str, Any] = {}
        self._on_reevaluation_callbacks: List[Callable] = []

    def list_decision_engines(self):
        """"""

    def get_decision_engine(self, name: str):
        """"""

    def select_decision_engine(self, name: str = None):
        """"""
        if name is None:
            engine = self._decide_decision_engine()
        else:
            engine = self.get_decision_engine(name)
        return engine

    def run_decision_engine(self, engine: DecisionEngine):
        """"""
        decision = engine.evaluate()
        return decision

    def _decide_decision_engine(self, context: Dict[str, Any] = None):
        """"""
        decision = self.run_decision_engine(DecisionRouterEngine(context=context))
        return decision


# ====================================================================================================================||

# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||
