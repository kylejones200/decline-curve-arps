"""Shared helpers for discrete demos: bootstrap, config, plotting."""

from .cli import run_demo
from .config import Config, ensure_dirs, load_config, resolve_path
from .plotting import (
    apply_minimal_style,
    as_axes,
    new_figure,
    plot_ternary,
    save_hero,
    savefig,
)

__all__ = [
    "Config",
    "apply_minimal_style",
    "as_axes",
    "ensure_dirs",
    "load_config",
    "new_figure",
    "plot_ternary",
    "resolve_path",
    "run_demo",
    "save_hero",
    "savefig",
]
