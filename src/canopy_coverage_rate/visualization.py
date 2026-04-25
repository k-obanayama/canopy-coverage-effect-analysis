"""Visualization file-system helpers."""

from __future__ import annotations

from pathlib import Path


OUTPUT_SUBDIRS = ("figures", "tables", "reports")


def ensure_output_dirs(base_dir: str | Path = "outputs") -> dict[str, Path]:
    """Create standard output directories and return their paths."""

    base_path = Path(base_dir)
    paths: dict[str, Path] = {}
    for name in OUTPUT_SUBDIRS:
        path = base_path / name
        path.mkdir(parents=True, exist_ok=True)
        paths[name] = path
    return paths

