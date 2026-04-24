from typing import List, Optional
from pydantic import BaseModel, Field

class UserIntent(BaseModel):
    tool: str = Field(description="The tool to use: fd, rg, plocate, find, or locate")
    name_pattern: Optional[str] = None
    extension: Optional[str] = None
    file_type: Optional[str] = None # file, directory, symlink
    modified_time: Optional[str] = None
    exclude_path: List[str] = []
    hidden_files: bool = False
    ignored_files: bool = False
    case_sensitivity: Optional[str] = None # sensitive, ignore, smart
    search_pattern: Optional[str] = None # for rg
    size: Optional[str] = None
    depth: Optional[int] = None
    intents: List[str] = Field(default_factory=list, description="List of detected intent keys for RAG lookup")

class CommandResult(BaseModel):
    command: str
    explanation: str
