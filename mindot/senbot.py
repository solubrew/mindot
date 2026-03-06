import json
from typing import Any, Dict, List, Optional

try:
    from senbot.agent.tools.base import Tool
    SENBOT_AVAILABLE = True
except ImportError:
    # Fallback to a simple class if senbot is not installed in the current environment
    class Tool:
        def __init__(self, *args, **kwargs): pass
        async def execute(self, **kwargs): pass
    SENBOT_AVAILABLE = False

# Import from core using absolute import
from mindot.core import Engine, Decision

class MindOTTool(Tool):
    """
    A SenBot Tool that exposes MindOT decision making capabilities to agents.
    """
    def __init__(self, engine: Optional[Engine] = None):
        self._engine = engine or Engine()
        super().__init__()

    @property
    def name(self) -> str:
        return "mindot"

    @property
    def description(self) -> str:
        return (
            "Make complex decisions using multi-criteria analysis, simulations, "
            "and other advanced methods. Context should contain the decision parameters."
        )

    @property
    def parameters(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "context": {
                    "type": "object",
                    "description": "Decision context containing options, criteria, etc."
                },
                "method": {
                    "type": "string",
                    "description": "Specific method name to use (optional)"
                }
            },
            "required": ["context"]
        }

    async def execute(self, context: Dict[str, Any], method: Optional[str] = None, **kwargs: Any) -> str:
        """
        Executes MindOT engine with provided context.
        """
        try:
            if method:
                # Find the specific method if requested
                selected_methods = [m for m in self._engine.methods if m.name == method]
                if not selected_methods:
                    return f"Error: Method '{method}' not found in engine."
                
                # Temporarily use only this method
                original_methods = self._engine.methods
                self._engine.methods = selected_methods
                decisions = self._engine.decide(context)
                self._engine.methods = original_methods
            else:
                decisions = self._engine.decide(context)

            if not decisions:
                return "No decisions were reached."

            # Format decisions for the agent
            results = []
            for d in decisions:
                results.append({
                    "outcome": d.outcome,
                    "confidence": d.confidence,
                    "explanation": d.explanation,
                    "reasoning": d.reasoning
                })

            return json.dumps(results, indent=2)

        except Exception as e:
            return f"Error making decision: {str(e)}"
