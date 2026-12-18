"""Central settings. Every limit lives here so we never scatter 'magic numbers'."""
import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    data_dir: Path = Path(os.getenv("DATA_DIR", "data"))
    max_file_bytes: int = int(os.getenv("MAX_FILE_BYTES", 200_000))  # skip files > 200 KB
    max_files: int = int(os.getenv("MAX_FILES", 3000))               # protect free hosting
    clone_timeout_s: int = int(os.getenv("CLONE_TIMEOUT_S", 120))


settings = Settings()
