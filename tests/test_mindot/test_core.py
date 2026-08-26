import pytest
from mindot.core import Engine, Decision
from mindot.models import SampleModel
from mindot.methods import SimpleDecisionMethod

def test_engine_basic_decision():
    # Setup
    model_a = SampleModel("ModelA", {"task1": "approve", "task2": "reject"})
    model_b = SampleModel("ModelB", {"task1": "approve", "task2": "approve"})
    
    method = SimpleDecisionMethod("ConsensusMethod", [model_a, model_b])
    engine = Engine([method])
    
    # Execution 1: Consensus
    decisions_1 = engine.decide({"target": "task1"})
    assert len(decisions_1) == 1
    assert decisions_1[0].outcome == "approve"
    assert decisions_1[0].reasoning["method"] == "ConsensusMethod"
    
    # Execution 2: No consensus
    decisions_2 = engine.decide({"target": "task2"})
    assert len(decisions_2) == 1
    assert decisions_2[0].outcome == "undecided"

def test_engine_add_method():
    engine = Engine()
    model = SampleModel("Model", {"x": "y"})
    method = SimpleDecisionMethod("Method", [model])
    
    engine.add_method(method)
    assert len(engine.methods) == 1
    
    decisions = engine.decide({"target": "x"})
    assert decisions[0].outcome == "y"
