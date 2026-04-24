import asyncio
import json
import os
from query_tool.providers import Provider
from query_tool.engine import QueryEngine
from query_tool.models import UserIntent
from query_tool.logger import LOG_FILE

class MockProvider(Provider):
    async def list_models(self):
        return ["mock-model"]

    async def complete(self, prompt, system_prompt=None):
        if "Analyze" in (system_prompt or ""):
            return json.dumps({
                "tool": "fd",
                "extension": "js",
                "intents": ["extension"]
            })
        else:
            return json.dumps({
                "command": "fdfind -e js",
                "explanation": "Uses -e for extension"
            })

async def verify_verbose():
    if os.path.exists(LOG_FILE):
        os.remove(LOG_FILE)

    engine = QueryEngine(MockProvider(), verbose=True)
    prompt = "find js files"

    intent = await engine.extract_intent(prompt)
    result = await engine.generate_command(prompt, intent)

    print(f"Command: {result.command}")

    if os.path.exists(LOG_FILE):
        print(f"Log file {LOG_FILE} created.")
        with open(LOG_FILE, "r") as f:
            lines = f.readlines()
            print(f"Log file has {len(lines)} entries.")
            for line in lines:
                entry = json.loads(line)
                print(f"Event: {entry['event']}")
    else:
        print("Log file NOT created!")

if __name__ == "__main__":
    asyncio.run(verify_verbose())
