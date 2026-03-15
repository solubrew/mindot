import sys
from unittest.mock import MagicMock
import json
import asyncio

# Mock glain and senbot if not present to allow testing the integration logic
sys.modules['glain'] = MagicMock()
sys.modules['senbot'] = MagicMock()
sys.modules['senbot.agent'] = MagicMock()
sys.modules['senbot.agent.tools'] = MagicMock()
sys.modules['senbot.agent.tools.base'] = MagicMock()

# Ensure that if senbot.agent.tools.base.Tool is accessed, it's a class
class MockTool:
    def __init__(self, *args, **kwargs): pass
    async def execute(self, **kwargs): pass

sys.modules['senbot.agent.tools.base'].Tool = MockTool

import pytest

from mindot.core import Engine
from mindot.integration.glain import GlainModel
from mindot.integration.senbot import MindOTTool
from mindot.mcda import OptionWeigher

def test_glain_model_integration():
    print("Testing GlainModel integration...")
    mock_engine = MagicMock()
    mock_engine.query.return_value = [{"content": "found context", "similarity": 0.9}]
    
    model = GlainModel("GlainSearch", engine=mock_engine)
    result = model.predict("test query")
    
    assert result[0]["content"] == "found context"
    mock_engine.query.assert_called_once_with("test query")
    print("✓ GlainModel integration test passed")

@pytest.fixture
def anyio_backend():
    return 'asyncio'

@pytest.mark.anyio
async def test_senbot_tool_integration():
    print("Testing MindOTTool integration...")
    # Setup MindOT Engine
    criteria = {"cost": -1.0, "quality": 2.0}
    weigher = OptionWeigher("MCDA", criteria)
    engine = Engine([weigher])
    
    # Setup SenBot Tool
    tool = MindOTTool(engine)
    
    context = {
        "options": [
            {"name": "OptionA", "cost": 100, "quality": 10},
            {"name": "OptionB", "cost": 50, "quality": 5}
        ]
    }
    
    result_str = await tool.execute(context=context)
    result = json.loads(result_str)
    
    print(f"Decision result: {result}")
    assert len(result) == 1
    # Check if the result is correct based on OptionWeigher logic
    # OptionA: 100*-1 + 10*2 = -100 + 20 = -80
    # OptionB: 50*-1 + 5*2 = -50 + 10 = -40
    # OptionB should be better (higher score)
    assert result[0]["outcome"]["name"] == "OptionB"
    print("✓ MindOTTool integration test passed")

if __name__ == "__main__":
    test_glain_model_integration()
    asyncio.run(test_senbot_tool_integration())
