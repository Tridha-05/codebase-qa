"""Walk a cloned repo and return the files we will index, plus why others were skipped."""
import os
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

from .filters import language_of, looks_binary, skip_dir, skip_reason


@dataclass
class SourceFile:
    path: str       # relative to repo root, e.g. "src/auth/login.py"  (used in citations)
    language: str
    size: int
    text: str

    @property
    def line_count(self) -> int:
        return self.text.count("\n") + 1


@dataclass
class WalkResult:
    files: list = field(default_factory=list)
    skipped: Counter = field(default_factory=Counter)


def walk_repo(root, max_bytes: int, max_files: int) -> WalkResult:
    root = Path(root).resolve()
    result = WalkResult()
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if not skip_dir(d)]  # prune: never enter these
        for fname in sorted(filenames):
            full = Path(dirpath) / fname
            if len(result.files) >= max_files:
                result.skipped["max_files_reached"] += 1
                continue
            if full.is_symlink():
                result.skipped["symlink"] += 1
                continue
            size = full.stat().st_size
            reason = skip_reason(full, size, max_bytes)
            if reason:
                result.skipped[reason] += 1
                continue
            raw = full.read_bytes()
            if looks_binary(raw[:1024]):
                result.skipped["binary"] += 1
                continue
            result.files.append(SourceFile(full.relative_to(root).as_posix(),
                                           language_of(full), size,
                                           raw.decode("utf-8", errors="replace")))
    return result
