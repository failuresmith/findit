import subprocess
import shutil
from typing import Optional, List, Tuple

class ToolManager:
    def __init__(self):
        self.tools = {
            "fd": self._find_executable(["fdfind", "fd"]),
            "rg": self._find_executable(["rg"]),
            "plocate": self._find_executable(["plocate", "locate"]),
            "find": self._find_executable(["find"]),
            "locate": self._find_executable(["locate", "plocate"]),
        }

    def _find_executable(self, names: List[str]) -> Optional[str]:
        for name in names:
            path = shutil.which(name)
            if path:
                return path
        return None

    def get_executable(self, tool: str) -> Optional[str]:
        return self.tools.get(tool)

    def is_available(self, tool: str) -> bool:
        return self.get_executable(tool) is not None

    def execute_command(self, command: str) -> Tuple[int, str]:
        """Executes the command and returns (returncode, output)"""
        # Note: We should be careful with shell=True, but since the user can edit the command
        # and we want to support pipes etc, we use it.
        try:
            result = subprocess.run(command, shell=True, capture_output=True, text=True)
            output = result.stdout
            if result.stderr:
                output += "\nErrors:\n" + result.stderr
            return result.returncode, output
        except Exception as e:
            return 1, str(e)

    def get_missing_tools(self) -> List[str]:
        return [name for name, path in self.tools.items() if path is None]
