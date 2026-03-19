"""Clear Aurora caches, temporary files, and optional outputs."""
from __future__ import annotations

import shutil
from pathlib import Path


CACHE_DIRS = [
    "aurora/memory/cache",
    "aurora/data/web_cache",
]

OUTPUT_DIRS = [
    "aurora/outputs/core",
    "aurora/outputs/local",
    "aurora/outputs/nexus",
]


def clear_cache(also_clear_outputs: bool = False, dry_run: bool = False) -> None:
    """Remove cache files and optionally output files.

    Args:
        also_clear_outputs: If ``True``, also clear output directories.
        dry_run:            If ``True``, only print what would be deleted.
    """
    dirs_to_clear = list(CACHE_DIRS)
    if also_clear_outputs:
        dirs_to_clear.extend(OUTPUT_DIRS)

    print("Aurora Cache Cleaner")
    print("=" * 40)
    if dry_run:
        print("DRY RUN – no files will be deleted.\n")

    total_files = 0
    for dir_path in dirs_to_clear:
        path = Path(dir_path)
        if not path.exists():
            print(f"  ⏭  {dir_path} (does not exist)")
            continue

        files = [f for f in path.iterdir() if f.is_file() and f.name != ".gitkeep"]
        print(f"  🗑  {dir_path}: {len(files)} file(s)")
        for f in files:
            print(f"       {f.name}")
            if not dry_run:
                f.unlink()
        total_files += len(files)

    # Clear __pycache__ directories
    for pycache in Path(".").rglob("__pycache__"):
        if not dry_run:
            shutil.rmtree(pycache, ignore_errors=True)

    action = "Would delete" if dry_run else "Deleted"
    print(f"\n{action} {total_files} file(s).")
    print("✅ Cache clear complete.")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Clear Aurora caches.")
    parser.add_argument("--outputs", action="store_true", help="Also clear output directories.")
    parser.add_argument("--dry-run", action="store_true", help="Preview without deleting.")
    args = parser.parse_args()
    clear_cache(also_clear_outputs=args.outputs, dry_run=args.dry_run)
