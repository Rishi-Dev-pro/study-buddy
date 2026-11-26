import os
from pathlib import Path


def database_path() -> Path:
    override = os.environ.get("DAYFLOW_DATABASE")
    if override:
        return Path(override).expanduser().resolve()
    local = Path(os.environ.get("LOCALAPPDATA", Path.home() / ".local" / "share"))
    return local / "DayFlow" / "dayflow.sqlite3"
