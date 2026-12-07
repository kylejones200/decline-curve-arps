"""YAML config helpers for demos (config + code = output)."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Mapping, Sequence

import yaml


def load_config(path: str | Path) -> dict[str, Any]:
    path = Path(path).resolve()
    if not path.is_file():
        raise FileNotFoundError(f"config not found: {path}")
    with path.open() as f:
        cfg = yaml.safe_load(f) or {}
    if not isinstance(cfg, Mapping):
        raise ValueError(f"config root must be a mapping: {path}")
    cfg = dict(cfg)
    cfg["_config_path"] = str(path)
    cfg["_root"] = str(path.parent)
    return cfg


def resolve_path(cfg: Mapping[str, Any], key: str, default: str | None = None) -> Path:
    """Resolve a paths.<key> entry relative to the demo root."""
    root = Path(cfg["_root"])
    rel = (cfg.get("paths") or {}).get(key, default)
    if rel is None:
        raise KeyError(f"paths.{key} missing in config and no default given")
    p = Path(rel)
    return p if p.is_absolute() else root / p


def ensure_dirs(cfg: Mapping[str, Any], *keys: str) -> dict[str, Path]:
    out: dict[str, Path] = {}
    for key in keys:
        path = resolve_path(cfg, key, default=key)
        path.mkdir(parents=True, exist_ok=True)
        out[key] = path
    return out


class Config:
    """Thin typed accessor over a loaded demo config dict."""

    def __init__(self, cfg: Mapping[str, Any]):
        self.raw = cfg
        self.run = dict(cfg.get("run") or {})
        self.paths = dict(cfg.get("paths") or {})
        self.root = Path(cfg["_root"])
        self.config_path = Path(cfg["_config_path"])

    @classmethod
    def load(cls, path: str | Path) -> Config:
        return cls(load_config(path))

    def get(self, key: str, default: Any = None) -> Any:
        return self.run.get(key, default)

    def int(self, key: str, default: int) -> int:
        return int(self.run.get(key, default))

    def float(self, key: str, default: float) -> float:
        return float(self.run.get(key, default))

    def bool(self, key: str, default: bool) -> bool:
        return bool(self.run.get(key, default))

    def list(self, key: str, default: Sequence[Any]) -> list[Any]:
        return list(self.run.get(key, default))

    def tuple(self, key: str, default: Sequence[Any]) -> tuple[Any, ...]:
        return tuple(self.list(key, default))

    def path_for(self, key: str, default: str | None = None) -> Path:
        return resolve_path(self.raw, key, default=default)

    def ensure(self, *keys: str) -> dict[str, Path]:
        return ensure_dirs(self.raw, *keys)
