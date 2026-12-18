"""Try Phase 1 from the terminal:
    python -m scripts.ingest_demo https://github.com/pallets/click
"""
import argparse
from collections import Counter

from app.core.config import settings
from app.ingestion.cloner import CloneError, clone_repo
from app.ingestion.walker import walk_repo


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--local", action="store_true", help="treat url as a local folder (testing)")
    args = ap.parse_args()
    try:
        folder = clone_repo(args.url, settings.data_dir / "repos",
                            settings.clone_timeout_s, allow_local=args.local)
    except CloneError as e:
        raise SystemExit(f"Error: {e}")
    res = walk_repo(folder, settings.max_file_bytes, settings.max_files)
    langs = Counter(f.language for f in res.files)
    print(f"Kept {len(res.files)} files, {sum(f.line_count for f in res.files)} lines")
    print("By language:", dict(langs.most_common()))
    print("Skipped:", dict(res.skipped))


if __name__ == "__main__":
    main()
