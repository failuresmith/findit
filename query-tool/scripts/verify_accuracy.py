import asyncio
import json
from query_tool.providers import Provider
from query_tool.engine import QueryEngine

class MockProvider(Provider):
    async def list_models(self): return ["mock"]
    async def complete(self, prompt, system_prompt=None):
        if "Analyze" in (system_prompt or ""):
            if "js" in prompt:
                return json.dumps({"tool": "fd", "extension": "js", "intents": ["extension"]})
            elif "TODO" in prompt:
                return json.dumps({"tool": "rg", "search_pattern": "TODO", "intents": ["search_pattern"]})
        else:
            if '"tool": "fd"' in prompt:
                return json.dumps({"command": "fdfind -e js", "explanation": "matches js"})
            elif '"tool": "rg"' in prompt:
                return json.dumps({"command": "rg TODO", "explanation": "searches TODO"})
        return "{}"

async def test_cases():
    engine = QueryEngine(MockProvider(), verbose=True)

    prompts = [
        "all js files",
        "search TODO"
    ]

    for p in prompts:
        print(f"Prompt: {p}")
        intent = await engine.extract_intent(p)
        result = await engine.generate_command(p, intent)
        print(f"Result: {result.command}\n")

if __name__ == "__main__":
    asyncio.run(test_cases())
