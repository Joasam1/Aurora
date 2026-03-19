"""File Manager – utilities for managing Aurora's file system."""
from __future__ import annotations

import json
import logging
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

logger = logging.getLogger("aurora.utils.file_manager")


class FileManager:
    """Centralised file I/O utilities for Aurora outputs and data."""

    def __init__(self, base_dir: str = "aurora/outputs") -> None:
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def save_json(self, data: Any, filename: str, subdir: str = "") -> Path:
        """Serialise *data* as JSON and write to *filename*.

        Args:
            data:     JSON-serialisable object.
            filename: Target file name (without path).
            subdir:   Optional subdirectory inside :attr:`base_dir`.

        Returns:
            Path to the written file.
        """
        target_dir = self.base_dir / subdir if subdir else self.base_dir
        target_dir.mkdir(parents=True, exist_ok=True)
        path = target_dir / filename
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2, ensure_ascii=False, default=str)
        logger.info("Saved JSON → %s", path)
        return path

    def load_json(self, filepath: str) -> Any:
        """Load a JSON file.

        Args:
            filepath: Path to the JSON file.

        Returns:
            Deserialised Python object.
        """
        path = Path(filepath)
        if not path.exists():
            logger.error("File not found: %s", filepath)
            return None
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)

    def save_text(self, text: str, filename: str, subdir: str = "") -> Path:
        """Write *text* to a plain-text file.

        Args:
            text:     Content to write.
            filename: Target file name.
            subdir:   Optional subdirectory.

        Returns:
            Path to the written file.
        """
        target_dir = self.base_dir / subdir if subdir else self.base_dir
        target_dir.mkdir(parents=True, exist_ok=True)
        path = target_dir / filename
        path.write_text(text, encoding="utf-8")
        logger.info("Saved text → %s", path)
        return path

    def list_files(self, subdir: str = "", pattern: str = "*") -> List[Path]:
        """List files matching *pattern* in *subdir*.

        Args:
            subdir:  Subdirectory to search.
            pattern: Glob pattern (default ``"*"``).

        Returns:
            List of matching :class:`~pathlib.Path` objects.
        """
        target = self.base_dir / subdir if subdir else self.base_dir
        return sorted(target.glob(pattern))

    def delete_file(self, filepath: str) -> bool:
        """Delete a file.

        Args:
            filepath: Path to the file to delete.

        Returns:
            ``True`` if deleted successfully, ``False`` otherwise.
        """
        path = Path(filepath)
        if path.exists():
            path.unlink()
            logger.info("Deleted: %s", path)
            return True
        logger.warning("File to delete not found: %s", filepath)
        return False

    def archive(self, subdir: str, archive_name: Optional[str] = None) -> Path:
        """Compress *subdir* into a zip archive.

        Args:
            subdir:       Subdirectory to archive.
            archive_name: Archive filename (default: ``<subdir>_<timestamp>.zip``).

        Returns:
            Path to the created archive.
        """
        source = self.base_dir / subdir
        if not source.exists():
            raise FileNotFoundError(f"Directory not found: {source}")
        ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        name = archive_name or f"{subdir}_{ts}"
        archive_path = self.base_dir / name
        shutil.make_archive(str(archive_path), "zip", str(source))
        final_path = Path(str(archive_path) + ".zip")
        logger.info("Archived %s → %s", source, final_path)
        return final_path
