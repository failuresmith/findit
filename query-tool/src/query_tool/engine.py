import json
from typing import Optional
from .providers import Provider
from .models import UserIntent, CommandResult
from .context import get_context_for_intents
from .logger import log_event

INTENT_EXTRACTION_PROMPT = """
Analyze the user prompt and extract search intents for Linux CLI tools (fd, rg, plocate, find, locate).
Return a JSON object matching this structure:
{
  "tool": "fd" | "rg" | "plocate" | "find" | "locate",
  "name_pattern": "...",
  "extension": "...",
  "file_type": "file" | "directory" | "symlink",
  "modified_time": "...",
  "exclude_path": ["..."],
  "hidden_files": true | false,
  "ignored_files": true | false,
  "case_sensitivity": "sensitive" | "ignore" | "smart",
  "search_pattern": "...",
  "size": "...",
  "depth": 1,
  "intents": ["extension", "modified_time", ...]
}

Valid intents for the "intents" list are:
extension, modified_time, exclude_path, hidden_files, ignored_files, file_type, depth, size, case_sensitivity, context

Example:
Prompt: "find all javascript files changed in the last 24 hours excluding node_modules"
Output:
{
  "tool": "fd",
  "extension": "js",
  "modified_time": "24 hours",
  "exclude_path": ["node_modules"],
  "intents": ["extension", "modified_time", "exclude_path"]
}
"""

COMMAND_GENERATION_PROMPT = """
You are a Linux CLI expert. Generate a command based on the extracted intent and the provided man page context.
ONLY return a JSON object:
{{
  "command": "the full command to execute",
  "explanation": "brief explanation of switches used"
}}

Man page context:
{context}

User Intent:
{intent_json}
"""

class QueryEngine:
    def __init__(self, provider: Provider, verbose: bool = False):
        self.provider = provider
        self.verbose = verbose

    async def extract_intent(self, prompt: str) -> UserIntent:
        if self.verbose:
            log_event("intent_extraction_start", {"prompt": prompt})

        response = await self.provider.complete(prompt, system_prompt=INTENT_EXTRACTION_PROMPT)

        if self.verbose:
            log_event("intent_extraction_raw_response", {"response": response})

        try:
            start = response.find('{')
            end = response.rfind('}') + 1
            json_str = response[start:end]
            data = json.loads(json_str)
            intent = UserIntent(**data)

            if self.verbose:
                log_event("intent_extraction_success", {"intent": intent.model_dump()})
            return intent
        except Exception as e:
            if self.verbose:
                log_event("intent_extraction_failure", {"error": str(e), "response": response})
            raise ValueError(f"Failed to parse intent: {e}\nResponse: {response}")

    async def generate_command(self, prompt: str, intent: UserIntent) -> CommandResult:
        context = get_context_for_intents(intent.tool, intent.intents)

        if self.verbose:
            log_event("command_generation_start", {
                "tool": intent.tool,
                "intents": intent.intents,
                "context_preview": context[:500] + "..." if len(context) > 500 else context
            })

        intent_json = intent.model_dump_json(indent=2)
        full_prompt = COMMAND_GENERATION_PROMPT.format(context=context, intent_json=intent_json)

        response = await self.provider.complete(full_prompt)

        if self.verbose:
            log_event("command_generation_raw_response", {"response": response})

        try:
            start = response.find('{')
            end = response.rfind('}') + 1
            json_str = response[start:end]
            data = json.loads(json_str)
            result = CommandResult(**data)

            if self.verbose:
                log_event("command_generation_success", {"result": result.model_dump()})
            return result
        except Exception as e:
            if self.verbose:
                log_event("command_generation_failure", {"error": str(e), "response": response})
            raise ValueError(f"Failed to generate command: {e}\nResponse: {response}")
