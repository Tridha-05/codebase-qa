"""Download (clone) a public GitHub repo safely."""
import os
import re
import shutil
import stat
import subprocess
from pathlib import Path

# Only accept https://github.com/<owner>/<repo>. Blocks file://, ssh, other hosts.
GITHUB_RE = re.compile(r"^https://github\.com/([\w.-]+)/([\w.-]+?)(?:\.git)?/?$")


class CloneError(Exception):
    """Raised with a human-readable message when cloning fails."""


def parse_github_url(url: str) -> tuple[str, str]:
    m = GITHUB_RE.match(url.strip())
    if not m:
        raise CloneError("Only URLs like https://github.com/<owner>/<repo> are allowed.")
    return m.group(1), m.group(2)


def _make_writable(func, path, _exc):
    # Windows marks .git files read-only; unlock then retry deleting.
    os.chmod(path, stat.S_IWRITE)
    func(path)


def clone_repo(url: str, dest_root, timeout_s: int = 120, allow_local: bool = False) -> Path:
    """Shallow-clone `url` into dest_root. Returns the folder path.
    allow_local=True lets tests clone from a local folder (never enable for users)."""
    dest_root = Path(dest_root)
    dest_root.mkdir(parents=True, exist_ok=True)

    if allow_local and Path(url).is_dir():
        source, name = str(Path(url).resolve()), Path(url).resolve().name
    else:
        owner, repo = parse_github_url(url)
        source, name = f"https://github.com/{owner}/{repo}.git", f"{owner}__{repo}"

    dest = dest_root / name
    if dest.exists():
        shutil.rmtree(dest, onerror=_make_writable)

    # List form (no shell=True) => user input can't inject shell commands.
    cmd = ["git", "clone", "--depth", "1", "--single-branch", "--", source, str(dest)]
    try:
        subprocess.run(cmd, check=True, capture_output=True, text=True, timeout=timeout_s)
    except subprocess.TimeoutExpired:
        raise CloneError(f"Cloning took longer than {timeout_s}s. Repo may be too big.")
    except subprocess.CalledProcessError as e:
        raise CloneError(f"git clone failed: {e.stderr.strip()[:300]}")
    return dest
