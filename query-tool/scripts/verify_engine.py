import asyncio
import json
from query_tool.providers import Provider
from query_tool.engine import QueryEngine
from query_tool.models import UserIntent

class MockProvider(Provider):
    async def list_models(self):
        return ["mock-model"]

    async def complete(self, prompt, system_prompt=None):
        if "Analyze the user prompt" in (system_prompt or ""):
            return json.dumps({
                "tool": "fd",
                "extension": "js",
                "modified_time": "24 hours",
                "exclude_path": ["node_modules"],
                "intents": ["extension", "modified_time", "exclude_path"]
            })
        else:
            return json.dumps({
                "command": "fdfind -e js --changed-within 24h -E node_modules",
                "explanation": "Uses -e for extension, --changed-within for time, and -E to exclude node_modules"
            })

async def main():
    engine = QueryEngine(MockProvider())
    prompt = "find all javascript files changed in the last 24 hours excluding node_modules"

    print(f"Prompt: {prompt}")
    intent = await engine.extract_intent(prompt)
    print(f"Extracted Intent: {intent}")

    result = await engine.generate_command(prompt, intent)
    print(f"Generated Command: {result.command}")
    print(f"Explanation: {result.explanation}")

if __name__ == "__main__":
    asyncio.run(main())
