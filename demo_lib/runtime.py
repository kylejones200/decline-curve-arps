"""Locate the demos root (directory containing demo_lib/) and put it on sys.path."""

from __future__ import annotations

import sys
from pathlib import Path


def find_demos_root(start: str | Path) -> Path:
    start = Path(start).resolve()
    for parent in (start, *start.parents):
        if (parent / "demo_lib").is_dir():
            return parent
    raise RuntimeError(f"demo_lib/ not found above {start}")


def demo_root(demo_file: str | Path) -> Path:
    """Return the demo project dir and ensure demos/ is importable."""
    root = Path(demo_file).resolve().parent
    demos = find_demos_root(root)
    path = str(demos)
    if path not in sys.path:
        sys.path.insert(0, path)
    return root
