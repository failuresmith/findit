import os
import subprocess
from pathlib import Path
from typing import List, Dict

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
}

# Simplified for find/locate as they are fallback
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
            # Handle fdfind specifically as it is often aliased or renamed
            cmd_tool = tool
            if tool == "fd":
                if subprocess.run(["which", "fdfind"], capture_output=True).returncode == 0:
                    cmd_tool = "fdfind"

            # Using MANWIDTH=120 to get consistent layout
            env = os.environ.copy()
            env["MANWIDTH"] = "120"
            result = subprocess.run(["man", cmd_tool], env=env, capture_output=True, text=True)
            if result.returncode == 0:
                # Use col -bx to clean up backspaces and other formatting
                clean_process = subprocess.run(["col", "-bx"], input=result.stdout, capture_output=True, text=True)
                cache_path.write_text(clean_process.stdout)
            else:
                # If man fails, maybe it's not installed or no man page
                cache_path.write_text("")
        except Exception:
            cache_path.write_text("")

def get_context_for_intents(tool: str, intents: List[str]) -> str:
    ensure_man_cache(tool)
    cache_path = get_man_path(tool)
    if not cache_path.exists() or cache_path.stat().st_size == 0:
        return ""

    terms = set()
    mapping = {}
    if tool == "fd" or tool == "fdfind":
        mapping = INTENT_TO_FD_TERMS
    elif tool == "rg":
        mapping = INTENT_TO_RG_TERMS
    elif tool == "find":
        mapping = INTENT_TO_FIND_TERMS

    for intent in intents:
        if intent in mapping:
            terms.update(mapping[intent])

    if not terms:
        return ""

    # Use rg to extract sections
    pattern = "|".join(terms)
    try:
        # rg -n -C 4 -- 'pattern' cache_path
        result = subprocess.run(
            ["rg", "-C", "4", "--", pattern, str(cache_path)],
            capture_output=True,
            text=True
        )
        return result.stdout
    except Exception:
        return ""

def get_full_context(tool: str) -> str:
    ensure_man_cache(tool)
    cache_path = get_man_path(tool)
    if cache_path.exists():
        return cache_path.read_text()
    return ""
