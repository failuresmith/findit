import pytest
from query_tool.tools import ToolManager
from query_tool.providers import Provider
from query_tool.engine import QueryEngine
from query_tool.models import UserIntent
import json

class MockProvider(Provider):
    async def list_models(self):
        return ["test-model"]
    async def complete(self, prompt, system_prompt=None):
        if "Analyze" in (system_prompt or ""):
            return json.dumps({"tool": "fd", "intents": ["extension"]})
        return json.dumps({"command": "test-cmd", "explanation": "test-exp"})

def test_tool_manager_detection():
    tm = ToolManager()
    # fdfind should be found as we installed it
    assert tm.get_executable("fd") is not None
    assert tm.is_available("rg") is True

@pytest.mark.asyncio
async def test_engine_extract_intent():
    provider = MockProvider()
    engine = QueryEngine(provider)
    intent = await engine.extract_intent("some prompt")
    assert intent.tool == "fd"
    assert "extension" in intent.intents

@pytest.mark.asyncio
async def test_engine_generate_command():
    provider = MockProvider()
    engine = QueryEngine(provider)
    intent = UserIntent(tool="fd", intents=["extension"])
    result = await engine.generate_command("some prompt", intent)
    assert result.command == "test-cmd"
    assert result.explanation == "test-exp"
