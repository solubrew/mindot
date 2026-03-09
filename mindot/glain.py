from typing import Any, Dict, Optional, List, Callable

try:
    from glain import ContextEngine
    GLAIN_AVAILABLE = True
except ImportError:
    GLAIN_AVAILABLE = False

# Import Model from core using absolute import
from mindot.core import Model, Engine

class GlainModel(Model):
    """
    A MindOT Model that uses Glain Context Engine to provide data or predictions.
    """
    def __init__(self, name: str, db_path: str = "glain.db", engine: Optional[Any] = None):
        super().__init__(name)
        self._on_context_added_callbacks: List[Callable] = []
        if engine:
            self.engine = engine
        elif GLAIN_AVAILABLE:
            self.engine = ContextEngine(db_path=db_path)
        else:
            self.engine = None

    def on_context_added(self, callback: Callable):
        """
        Register a callback to be triggered when new context is added.
        """
        self._on_context_added_callbacks.append(callback)

    def add_context(self, context_data: Any):
        """
        Adds new context to Glain and triggers re-evaluation if significant.
        """
        if not self.engine:
            return False
            
        # Simulate adding context to Glain
        if hasattr(self.engine, 'add_context'):
            self.engine.add_context(context_data)
        
        # Trigger callbacks for proactive re-evaluation
        for callback in self._on_context_added_callbacks:
            callback(context_data)
        return True

    def predict(self, input_data: Any) -> Any:
        """
        Uses Glain to query for context related to input_data.
        """
        if not self.engine:
            return "Glain not available"
        
        # If input_data is a string, use it as a query
        if isinstance(input_data, str):
            results = self.engine.query(input_data)
            return results
        
        # If input_data is a dict, look for 'query'
        if isinstance(input_data, dict) and "query" in input_data:
            results = self.engine.query(input_data["query"])
            return results
            
        return "Invalid input for GlainModel"
