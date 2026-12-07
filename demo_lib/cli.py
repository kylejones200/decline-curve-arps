"""CLI entry helper: --config → main(config_path), log saved beside the project."""

from __future__ import annotations

import argparse
import sys
import time
import traceback
from collections.abc import Callable
from datetime import datetime, timezone
from pathlib import Path


class _Tee:
    def __init__(self, *streams):
        self.streams = streams

    def write(self, data: str) -> int:
        for stream in self.streams:
            stream.write(data)
            stream.flush()
        return len(data)

    def flush(self) -> None:
        for stream in self.streams:
            stream.flush()


def project_log_path(config_path: Path) -> Path:
    """Canonical log for a demo: <project>/logs/latest.log."""
    log_dir = config_path.resolve().parent / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    return log_dir / "latest.log"


def run_demo(main: Callable[[Path], None], default_config: Path, description: str | None = None) -> None:
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--config", type=Path, default=None)
    args = parser.parse_args()
    config = (args.config or default_config).resolve()
    log_path = project_log_path(config)

    started = time.perf_counter()
    code = 0
    stdout, stderr = sys.stdout, sys.stderr
    with log_path.open("w", encoding="utf-8") as log:
        log.write(
            f"# config: {config}\n"
            f"# started: {datetime.now(timezone.utc).isoformat()}\n"
            f"{'=' * 72}\n"
        )
        log.flush()
        sys.stdout = _Tee(stdout, log)
        sys.stderr = _Tee(stderr, log)
        try:
            main(config)
        except SystemExit as exc:
            code = int(exc.code or 0)
            if code:
                raise
        except Exception:
            code = 1
            traceback.print_exc()
            raise
        finally:
            elapsed = time.perf_counter() - started
            sys.stdout = stdout
            sys.stderr = stderr
            log.write(f"\n----- exit {code} in {elapsed:.2f}s -----\n")
            log.flush()
    print(f"log: {log_path}")
