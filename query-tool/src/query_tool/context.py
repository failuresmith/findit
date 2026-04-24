import os
import subprocess
import re
from pathlib import Path
from typing import List, Dict, Optional

CONFIG_DIR = Path.home() / ".config" / "query-tool"
MAN_CACHE_DIR = CONFIG_DIR / "man_pages"

INTENT_TO_FD_TERMS = {
    "extension": ["--extension", "-e"],
    "modified_time": ["--changed-within", "--changed-before"],
    "exclude_path": ["--exclude", "-E"],
    "hidden_files": ["--hidden", "-H"],
    "ignored_files": ["--no-ignore", "--unrestricted"],
    "file_type": ["--type", "-t"],
    "depth": ["--max-depth", "--min-depth"],
    "size": ["--size", "-S"],
}

INTENT_TO_RG_TERMS = {
    "extension": ["-g", "--glob"],
    "file_type": ["-t", "--type"],
    "hidden_files": ["--hidden", "-."],
    "ignored_files": ["--no-ignore", "--unrestricted"],
    "case_sensitivity": ["-i", "--ignore-case", "-s", "--case-sensitive", "-S", "--smart-case"],
    "context": ["-C", "--context", "-B", "--before-context", "-A", "--after-context"],
    "search_pattern": ["regexp", "pattern"],
}

INTENT_TO_PLOCATE_TERMS = {
    "name_pattern": ["--regexp", "-r", "--basename", "-b"],
    "case_sensitivity": ["--ignore-case", "-i"],
    "count": ["--count", "-c"],
    "limit": ["--limit", "-l"],
}

INTENT_TO_FIND_TERMS = {
    "name": ["-name", "-iname"],
    "file_type": ["-type"],
    "modified_time": ["-mtime", "-mmin", "-newer"],
    "size": ["-size"],
}

def get_man_path(tool: str) -> Path:
    return MAN_CACHE_DIR / f"{tool}.man.txt"

def ensure_man_cache(tool: str):
    MAN_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_path = get_man_path(tool)
    if not cache_path.exists():
        try:
            cmd_tool = tool
            if tool == "fd":
                if subprocess.run(["which", "fdfind"], capture_output=True).returncode == 0:
                    cmd_tool = "fdfind"

            env = os.environ.copy()
            env["MANWIDTH"] = "120"
            result = subprocess.run(["man", cmd_tool], env=env, capture_output=True, text=True)
            if result.returncode == 0:
                clean_process = subprocess.run(["col", "-bx"], input=result.stdout, capture_output=True, text=True)
                cache_path.write_text(clean_process.stdout)
            else:
                cache_path.write_text("")
        except Exception:
            cache_path.write_text("")

def get_context_for_intents(tool: str, intents: List[str], user_prompt: Optional[str] = None) -> str:
    ensure_man_cache(tool)
    cache_path = get_man_path(tool)
    if not cache_path.exists() or cache_path.stat().st_size == 0:
        return ""

    # Pass 1: Intent -> known flags
    terms = set()
    mapping = {}
    if tool in ["fd", "fdfind"]:
        mapping = INTENT_TO_FD_TERMS
    elif tool == "rg":
        mapping = INTENT_TO_RG_TERMS
    elif tool in ["plocate", "locate"]:
        mapping = INTENT_TO_PLOCATE_TERMS
    elif tool == "find":
        mapping = INTENT_TO_FIND_TERMS

    for intent in intents:
        if intent in mapping:
            terms.update(mapping[intent])

    # Pass 2: User words -> fallback terms
    if user_prompt:
        # Extract potential keywords from prompt (simple split and filter)
        words = re.findall(r'\w+', user_prompt.lower())
        stop_words = {"find", "all", "the", "in", "with", "all", "of", "search", "for"}
        keywords = [w for w in words if w not in stop_words and len(w) > 3]
        # Add a few general fallback terms to keywords to ensure we get something
        keywords.extend(["modified", "changed", "exclude", "extension", "directory", "file", "size"])
        terms.update(keywords)

    if not terms:
        terms = {"options", "usage", "examples"}

    pattern = "|".join(re.escape(t) for t in terms)
    try:
        result = subprocess.run(
            ["rg", "-i", "-C", "5", "--", pattern, str(cache_path)],
            capture_output=True,
            text=True
        )
        return result.stdout
    except Exception:
        return ""
