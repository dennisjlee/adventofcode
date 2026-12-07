import inspect
import sys
from pathlib import Path


def input_path() -> Path:
    caller_frame = inspect.stack()[1]
    file_path = Path(caller_frame.filename)
    if len(sys.argv) > 1:
        return Path(sys.argv[1])
    return file_path.parent / "inputs" / file_path.with_suffix(".txt").name
