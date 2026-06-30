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
import random
from typing import Dict, Any, List, Callable, Optional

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



class OutcomeSimulator(Method):
    """
    Outcome Simulation: Simulates outcomes based on a simulation function.
    """
    def __init__(self, name: str, iterations: int = 100) -> None:
        super().__init__(name)
        self.iterations: int = iterations

    def evaluate(self, context: Dict[str, Any]) -> Decision:
        """
        Expects context to have 'options' (list of dicts) and 'simulate_fn' (callable).
        """
        options: List[Dict[str, Any]] = context.get("options", [])
        simulate_fn: Optional[Callable[..., Any]] = context.get("simulate_fn")
        if not options or not simulate_fn:
            return Decision(outcome=None, confidence=0.0, explanation="Missing options or simulate_fn.")

        sim_results: Dict[str, float] = {}
        for opt in options:
            opt_name: str = opt.get("name", "Unnamed")
            results: List[float] = [float(simulate_fn(opt, context)) for _ in range(self.iterations)]
            sim_results[opt_name] = sum(results) / len(results)

        # Pick option with highest average result
        best_opt_name: str = max(sim_results, key=sim_results.get)
        best_opt: Dict[str, Any] = next(opt for opt in options if opt.get("name") == best_opt_name)
        
        return Decision(
            outcome=best_opt,
            explanation=f"Top option is {best_opt_name} based on simulation.",
            reasoning={"sim_results": sim_results}
        )


class MultiAgentSimulator(Method):
    """
    Multi-Agent Simulation: Simulates outcomes based on the capabilities of multiple subagents.
    """
    def __init__(
        self,
        name: str,
        agents: Optional[List[Dict[str, Any]]] = None,
        iterations: int = 100
    ) -> None:
        super().__init__(name)
        self.agents: List[Dict[str, Any]] = agents or []
        self.iterations: int = iterations

    def add_agent(self, agent: Dict[str, Any]) -> None:
        self.agents.append(agent)

    def evaluate(self, context: Dict[str, Any]) -> Decision:
        """
        Expects context to have 'tasks' (list of dicts).
        Each task may require certain capabilities.
        Agents have capabilities and success probabilities.
        """
        tasks: List[Dict[str, Any]] = context.get("tasks", [])
        if not tasks or not self.agents:
            return Decision(outcome=None, confidence=0.0, explanation="Missing tasks or agents for simulation.")

        simulation_results: Dict[str, List[Dict[str, Any]]] = {}
        for task in tasks:
            task_name: str = task.get("name", "Unnamed Task")
            agent_outcomes: List[Dict[str, Any]] = []
            
            for agent in self.agents:
                agent_name: str = agent.get("name", "Unknown Agent")
                successes: int = 0
                
                # Check capability match
                required_cap: Optional[str] = task.get("required_capability")
                agent_caps: List[str] = agent.get("capabilities", [])
                
                capability_multiplier: float = 1.0
                if required_cap and required_cap not in agent_caps:
                    capability_multiplier = 0.1 # Significant penalty for missing capability
                
                base_success_prob: float = agent.get("success_probability", 0.5)
                
                for _ in range(self.iterations):
                    if random.random() < (base_success_prob * capability_multiplier):
                        successes += 1
                
                agent_outcomes.append({
                    "agent": agent_name,
                    "success_rate": successes / self.iterations
                })
            
            simulation_results[task_name] = agent_outcomes

        # Ranking tasks based on average success rate across all agents
        task_rankings: List[Dict[str, Any]] = []
        for task_name, outcomes in simulation_results.items():
            avg_success: float = sum(o["success_rate"] for o in outcomes) / len(outcomes)
            task_rankings.append({"task": task_name, "avg_success": avg_success})
        
        task_rankings.sort(key=lambda x: x["avg_success"], reverse=True)
        
        explanation: str = f"Top-ranked task based on multi-agent simulation is {task_rankings[0]['task']}."
        reasoning: Dict[str, Any] = {
            "task_rankings": task_rankings,
            "detailed_simulations": simulation_results
        }
        
        return Decision(
            outcome=task_rankings,
            explanation=explanation,
            reasoning=reasoning,
            metadata={"agent_count": len(self.agents)}
        )
# ====================================================================================================================||

# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||
