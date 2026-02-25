import random
from typing import Dict, Any, List, Callable, Optional
from .core import Method, Decision

class MultiAgentSimulator(Method):
    """
    Multi-Agent Simulation: Simulates outcomes based on the capabilities of multiple subagents.
    """
    def __init__(self, name: str, agents: Optional[List[Dict[str, Any]]] = None, iterations: int = 100):
        super().__init__(name)
        self.agents = agents or []
        self.iterations = iterations

    def add_agent(self, agent: Dict[str, Any]):
        self.agents.append(agent)

    def evaluate(self, context: Dict[str, Any]) -> Decision:
        """
        Expects context to have 'tasks' (list of dicts).
        Each task may require certain capabilities.
        Agents have capabilities and success probabilities.
        """
        tasks = context.get("tasks", [])
        if not tasks or not self.agents:
            return Decision(outcome=None, confidence=0.0, explanation="Missing tasks or agents for simulation.")

        simulation_results = {}
        for task in tasks:
            task_name = task.get("name", "Unnamed Task")
            agent_outcomes = []
            
            for agent in self.agents:
                agent_name = agent.get("name", "Unknown Agent")
                successes = 0
                
                # Check capability match
                required_cap = task.get("required_capability")
                agent_caps = agent.get("capabilities", [])
                
                capability_multiplier = 1.0
                if required_cap and required_cap not in agent_caps:
                    capability_multiplier = 0.1 # Significant penalty for missing capability
                
                base_success_prob = agent.get("success_probability", 0.5)
                
                for _ in range(self.iterations):
                    if random.random() < (base_success_prob * capability_multiplier):
                        successes += 1
                
                agent_outcomes.append({
                    "agent": agent_name,
                    "success_rate": successes / self.iterations
                })
            
            simulation_results[task_name] = agent_outcomes

        # Ranking tasks based on average success rate across all agents
        task_rankings = []
        for task_name, outcomes in simulation_results.items():
            avg_success = sum(o["success_rate"] for o in outcomes) / len(outcomes)
            task_rankings.append({"task": task_name, "avg_success": avg_success})
        
        task_rankings.sort(key=lambda x: x["avg_success"], reverse=True)
        
        explanation = f"Top-ranked task based on multi-agent simulation is {task_rankings[0]['task']}."
        reasoning = {
            "task_rankings": task_rankings,
            "detailed_simulations": simulation_results
        }
        
        return Decision(
            outcome=task_rankings,
            explanation=explanation,
            reasoning=reasoning,
            metadata={"agent_count": len(self.agents)}
        )
