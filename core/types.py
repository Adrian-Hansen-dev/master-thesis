from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Protocol


class StageStatus(str, Enum):
    OK = "OK"
    FAIL = "FAIL"
    ERROR = "ERROR"
    TIMEOUT = "TIMEOUT"

@dataclass(frozen=True)  # frozen=True -> input can't be modified after creation
class StageContext:
    repo: str                         
    project_dir: Path                 
    artifacts_dir: Path               # path to store artifacts of a stage (e.g. logs, reports, etc.)
    timeout_s: int = 600              # timeout to kill blocked stages 
    input_file: Path | None = None    # error logs from previous stage (only relevant for agent-fix stages)

@dataclass
class StageResult:
    status: StageStatus
    exit_code: int
    log_path: Path | None = None
    output_file: Path | None = None 
    metrics: dict[str, Any] = field(default_factory=dict)

class Stage(Protocol):
    name: str
    def run(self, ctx: StageContext) -> StageResult: ...