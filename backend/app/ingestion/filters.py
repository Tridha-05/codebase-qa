"""Rules deciding which files are worth indexing. Pure functions = easy to test."""
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", "venv", ".venv", "__pycache__", "dist", "build",
             "vendor", ".idea", ".vscode", ".next", "target", "coverage"}
SKIP_FILES = {"package-lock.json", "yarn.lock", "pnpm-lock.yaml", "poetry.lock", "Cargo.lock"}
SECRET_NAMES = {"id_rsa", "id_ed25519"}
SECRET_SUFFIXES = {".pem", ".key", ".p12", ".pfx"}

LANGUAGES = {
    ".py": "python", ".js": "javascript", ".jsx": "javascript", ".ts": "typescript",
    ".tsx": "typescript", ".java": "java", ".go": "go", ".rs": "rust", ".c": "c",
    ".h": "c", ".cpp": "cpp", ".cs": "csharp", ".rb": "ruby", ".php": "php",
    ".md": "markdown", ".json": "json", ".yml": "yaml", ".yaml": "yaml",
    ".toml": "toml", ".sql": "sql", ".sh": "shell", ".html": "html", ".css": "css",
}


def skip_dir(name: str) -> bool:
    return name in SKIP_DIRS


def language_of(path: Path) -> str:
    return LANGUAGES.get(path.suffix.lower(), "unknown")


def skip_reason(path: Path, size: int, max_bytes: int):
    """Return why a file is skipped, or None if it should be kept."""
    name = path.name
    if (name in SECRET_NAMES or path.suffix.lower() in SECRET_SUFFIXES
            or (name.startswith(".env") and not name.endswith(".example"))):
        return "secret"
    if name in SKIP_FILES or name.endswith(".min.js"):
        return "generated"
    if path.suffix.lower() not in LANGUAGES:
        return "unsupported_type"
    if size == 0:
        return "empty"
    if size > max_bytes:
        return "too_large"
    return None


def looks_binary(sample: bytes) -> bool:
    """Text files essentially never contain NUL bytes; binaries almost always do."""
    return b"\x00" in sample
