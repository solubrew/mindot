from typing import Any, Dict, Optional
from ..core import Model

try:
    from glain import ContextEngine
    GLAIN_AVAILABLE = True
except ImportError:
    GLAIN_AVAILABLE = False

class GlainModel(Model):
    """
    A MindOT Model that uses Glain Context Engine to provide data or predictions.
    """
    def __init__(self, name: str, db_path: str = "glain.db", engine: Optional[Any] = None):
        super().__init__(name)
        if engine:
            self.engine = engine
        elif GLAIN_AVAILABLE:
            self.engine = ContextEngine(db_path=db_path)
        else:
            self.engine = None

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
