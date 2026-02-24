import pytest
from mindot.core import Engine, Decision
from mindot.mcda import OptionWeigher
from mindot.simulation import OutcomeSimulator
from mindot.learning import LearningLoop
from mindot.rules import RuleEngine
from mindot.trees import DecisionTree, DecisionNode
from mindot.ab_test import ABTest
from mindot.stakeholder import StakeholderApproval

def test_option_weigher():
    criteria = {"cost": -1.0, "quality": 2.0} # Lower cost is better, higher quality is better
    weigher = OptionWeigher("MCDA", criteria)
    
    options = [
        {"name": "OptionA", "cost": 100, "quality": 10}, # Score: -100 + 20 = -80
        {"name": "OptionB", "cost": 50, "quality": 5}    # Score: -50 + 10 = -40 (Better)
    ]
    
    decision = weigher.evaluate({"options": options})
    assert decision.outcome["name"] == "OptionB"
    assert "scores" in decision.reasoning

def test_outcome_simulator():
    import random
    def sim_fn(opt, ctx):
        return opt["base_value"] + random.uniform(-5, 5)
    
    simulator = OutcomeSimulator("MonteCarlo", iterations=100)
    options = [
        {"name": "Stable", "base_value": 10},
        {"name": "Risky", "base_value": 12}
    ]
    
    decision = simulator.evaluate({"options": options, "simulate_fn": sim_fn})
    assert decision.outcome["name"] == "Risky"
    assert "sim_results" in decision.reasoning

def test_learning_loop():
    loop = LearningLoop()
    d = Decision(outcome="success", confidence=0.8, explanation="Test")
    idx = loop.record_decision({"input": 1}, d)
    assert idx == 0
    
    loop.record_feedback(idx, {"success": True})
    metrics = loop.get_performance_metrics()
    assert metrics["accuracy"] == 1.0

def test_rule_engine():
    rules = [
        {"condition": lambda ctx: ctx.get("age") >= 18, "outcome": "adult", "reason": "Age is 18+"},
        {"condition": lambda ctx: ctx.get("age") < 18, "outcome": "minor", "reason": "Age is < 18"}
    ]
    engine = RuleEngine("AgeRules", rules)
    
    d1 = engine.evaluate({"age": 20})
    assert d1.outcome == "adult"
    
    d2 = engine.evaluate({"age": 10})
    assert d2.outcome == "minor"

def test_decision_tree():
    root = DecisionNode("Root", children=[
        DecisionNode("IsAdult", condition=lambda ctx: ctx.get("age") >= 18, children=[
            DecisionNode("CanVote", outcome="yes", explanation="Adults can vote")
        ]),
        DecisionNode("IsMinor", condition=lambda ctx: ctx.get("age") < 18, children=[
            DecisionNode("CannotVote", outcome="no", explanation="Minors cannot vote")
        ])
    ])
    tree = DecisionTree("VoteTree", root)
    
    d1 = tree.evaluate({"age": 20})
    assert d1.outcome == "yes"
    
    d2 = tree.evaluate({"age": 10})
    assert d2.outcome == "no"

def test_ab_test():
    from mindot.methods import SimpleDecisionMethod
    from mindot.models import SampleModel
    
    m1 = SimpleDecisionMethod("A", [SampleModel("M1", {"x": "y"})])
    m2 = SimpleDecisionMethod("B", [SampleModel("M2", {"x": "y"})])
    
    ab = ABTest("TestAB", [m1, m2])
    d = ab.evaluate({"target": "x"})
    assert d.outcome == "y"
    assert "ab_test_method" in d.reasoning

def test_stakeholder_approval():
    stakeholder = StakeholderApproval("ManagerApproval", "Manager")
    
    # Case: Pending
    d1 = stakeholder.evaluate({})
    assert d1.outcome == "pending"
    
    # Case: Approved
    d2 = stakeholder.evaluate({"approvals": {"Manager": True}})
    assert d2.outcome == "approved"
    
    # Case: Rejected
    d3 = stakeholder.evaluate({"approvals": {"Manager": False}})
    assert d3.outcome == "rejected"

def test_bayesian():
    from mindot.bayesian import BayesianNetwork
    probs = {
        "is_sunny": {"happy": 0.8, "sad": 0.1},
        "is_raining": {"happy": 0.2, "sad": 0.7}
    }
    bn = BayesianNetwork("MoodBN", probs)
    
    d1 = bn.evaluate({"is_sunny": True})
    assert d1.outcome == "happy"
    
    d2 = bn.evaluate({"is_raining": True})
    assert d2.outcome == "sad"
