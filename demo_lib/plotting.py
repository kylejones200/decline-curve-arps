"""Minimalist matplotlib helpers shared by demos."""

from __future__ import annotations

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np

# Quiet, print-ready defaults: white ground, thin spines, no chartjunk.
MINIMAL_RC = {
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.facecolor": "white",
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.15,
    "axes.edgecolor": "#222222",
    "axes.labelcolor": "#222222",
    "axes.titlecolor": "#222222",
    "axes.linewidth": 0.8,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": False,
    "axes.axisbelow": True,
    "xtick.color": "#222222",
    "ytick.color": "#222222",
    "xtick.direction": "out",
    "ytick.direction": "out",
    "font.size": 11,
    "axes.titlesize": 13,
    "axes.labelsize": 11,
    "legend.frameon": False,
    "legend.fontsize": 10,
    "lines.linewidth": 1.6,
    "lines.markersize": 5,
}


def apply_minimal_style() -> None:
    """Apply the shared clean style (idempotent)."""
    mpl.rcParams.update(MINIMAL_RC)


def as_axes(axes) -> np.ndarray:
    """Normalize plt.subplots axes to a 1-D ndarray (handles n=1)."""
    return np.atleast_1d(axes).ravel()


def new_figure(width: float = 7.0, height: float = 4.5, **kwargs):
    apply_minimal_style()
    return plt.subplots(figsize=(width, height), **kwargs)


def savefig(fig, path: str | Path, dpi: int = 160, **kwargs) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    kwargs.setdefault("facecolor", "white")
    kwargs.setdefault("bbox_inches", "tight")
    kwargs.setdefault("pad_inches", 0.15)
    fig.savefig(path, dpi=dpi, **kwargs)
    plt.close(fig)
    print(f"wrote {path}")
    return path


def save_hero(fig, images_dir: str | Path, dpi: int = 160) -> Path:
    """Canonical clean figure every demo must produce: images/hero.png."""
    return savefig(fig, Path(images_dir) / "hero.png", dpi=dpi)


def ternary_to_xy(a: np.ndarray, b: np.ndarray, c: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """
    Map ternary fractions (a,b,c) with a+b+c=1 to Cartesian.
    Corner A (1,0,0) bottom-left, B (0,1,0) bottom-right, C (0,0,1) top.
    """
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    c = np.asarray(c, dtype=float)
    x = 0.5 * (2.0 * b + c) / (a + b + c)
    y = (np.sqrt(3) / 2.0) * c / (a + b + c)
    return x, y


def plot_ternary(
    ax,
    a: np.ndarray,
    b: np.ndarray,
    c: np.ndarray,
    *,
    labels: tuple[str, str, str] = ("A", "B", "C"),
    colors=None,
    group=None,
    title: str | None = None,
) -> None:
    """Minimal equilateral ternary scatter (pure matplotlib)."""
    total = np.asarray(a, float) + np.asarray(b, float) + np.asarray(c, float)
    a, b, c = a / total, b / total, c / total
    x, y = ternary_to_xy(a, b, c)
    h = np.sqrt(3) / 2.0

    corners = np.array([[0.0, 0.0], [1.0, 0.0], [0.5, h], [0.0, 0.0]])
    ax.plot(corners[:, 0], corners[:, 1], color="#222222", lw=1.0, zorder=1)

    for t in (0.2, 0.4, 0.6, 0.8):
        p1 = ternary_to_xy(1 - t, t, 0)
        p2 = ternary_to_xy(1 - t, 0, t)
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color="#e6e6e6", lw=0.6, zorder=0)
        p1 = ternary_to_xy(t, 1 - t, 0)
        p2 = ternary_to_xy(0, 1 - t, t)
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color="#e6e6e6", lw=0.6, zorder=0)
        p1 = ternary_to_xy(t, 0, 1 - t)
        p2 = ternary_to_xy(0, t, 1 - t)
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color="#e6e6e6", lw=0.6, zorder=0)

    palette = ("#222222", "#c0392b", "#888888", "#555555")
    if group is None:
        ax.scatter(x, y, s=32, c=colors or "#222222", zorder=3, linewidths=0)
    else:
        group = np.asarray(group)
        for i, g in enumerate(sorted(set(group.tolist()), key=str)):
            m = group == g
            ax.scatter(
                x[m],
                y[m],
                s=32,
                c=palette[i % len(palette)],
                label=str(g),
                zorder=3,
                linewidths=0,
            )
        ax.legend(loc="center left", bbox_to_anchor=(1.02, 0.5), borderaxespad=0.0)

    # Vertex labels sit just outside the corners — not stacked with the title.
    ax.text(-0.02, -0.055, labels[0], ha="right", va="top", fontsize=11, color="#222222")
    ax.text(1.02, -0.055, labels[1], ha="left", va="top", fontsize=11, color="#222222")
    ax.text(0.5, h + 0.045, labels[2], ha="center", va="bottom", fontsize=11, color="#222222")
    if title:
        ax.set_title(title, pad=22)
    ax.set_xlim(-0.12, 1.12)
    ax.set_ylim(-0.14, h + 0.16)
    ax.set_aspect("equal")
    ax.axis("off")
