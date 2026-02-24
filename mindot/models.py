from typing import Any
from .core import Model

class SampleModel(Model):
    """
    A simple model that provides fixed predictions based on input data.
    """
    def __init__(self, name: str, prediction_map: dict = None):
        super().__init__(name)
        self.prediction_map = prediction_map or {}

    def predict(self, input_data: Any) -> Any:
        return self.prediction_map.get(input_data, "unknown")
