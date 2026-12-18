"""Fixed-size, single-panel publication figures, independent of GUI state."""
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Sequence

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import AutoMinorLocator, MaxNLocator

from config import get_preset, GONG2024_COLORS


@dataclass(frozen=True)
class Curve:
    """A measured or derived series. Points are drawn in the supplied order."""
    x: Sequence[float]
    y: Sequence[float]
    label: str
    color: Optional[str] = None
    marker: Optional[str] = None  # use "" for a continuous trace
    filled: Optional[bool] = None
    linestyle: Optional[str] = None
    linewidth: Optional[float] = None
    markersize: Optional[float] = None


def _vectors(x, y):
    x, y = (np.asarray(v, dtype=float) for v in (x, y))
    if x.ndim != 1 or x.shape != y.shape or not x.size:
        raise ValueError("Expected non-empty, equal-length 1D arrays")
    if not (np.isfinite(x).all() and np.isfinite(y).all()):
        raise ValueError("Resolve missing or non-finite values explicitly before plotting")
    return x, y


def stack_metrics(current_a, stack_voltage_v, *, area_cm2, cells):
    """Area per cell in cm². Keep the signed total current and gross stack power."""
    if not np.isfinite(area_cm2) or area_cm2 <= 0:
        raise ValueError("area_cm2 must be positive and finite")
    if isinstance(cells, bool) or not isinstance(cells, (int, np.integer)) or cells <= 0:
        raise ValueError("cells must be a positive integer")
    current, voltage = _vectors(current_a, stack_voltage_v)
    power = current * voltage
    return dict(current_A=current, stack_voltage_V=voltage,
                current_density_A_cm2=current / area_cm2,
                cell_voltage_V=voltage / cells, power_W=power,
                power_density_W_cm2=power / (area_cm2 * cells))


def _line(axis, curve, index):
    x, y = _vectors(curve.x, curve.y)
    if not curve.label.strip():
        raise ValueError("Every curve needs a label")
    palette = tuple(GONG2024_COLORS.values())
    color = curve.color or palette[index % len(palette)]
    marker = curve.marker if curve.marker is not None else "os^D"[index % 4]
    filled = curve.filled if curve.filled is not None else index % 2 == 0
    style = curve.linestyle or ("-", "--", "-.", ":")[index % 4]
    return axis.plot(x, y, label=curve.label, color=color, marker=marker,
                     markerfacecolor=color if filled else "white",
                     markeredgecolor=color, markeredgewidth=0.9 if filled else 1.6,
                     linestyle=style, linewidth=curve.linewidth,
                     markersize=curve.markersize)[0]


def _legend(ax, lines, loc, columns):
    # Matplotlib's "best" normally considers only artists on one of the axes.
    positions = ("upper right", "upper left", "lower left", "lower right",
                 "upper center", "lower center", "center right", "center left", "center")
    candidates = positions if loc == "best" else (loc,)
    paths = [line.get_transform().transform_path(line.get_path()) for line in lines]
    pad = ax.figure.dpi * 6 / 72
    for candidate in candidates:
        legend = ax.legend(handles=lines, loc=candidate, ncol=columns,
                           frameon=False, borderaxespad=0.65, borderpad=0.2)
        box = legend.get_window_extent()
        safe = box.padded(pad)
        if (ax.bbox.contains(*box.min) and ax.bbox.contains(*box.max)
                and not any(p.intersects_bbox(safe, filled=False)
                            or safe.contains(*p.vertices[0]) for p in paths)):
            return
    raise ValueError("No clear in-frame legend position. Adjust limits, labels or columns.")


def plot_single(curves, *, xlabel, ylabel, right=(), right_ylabel=None,
                xlim=None, ylim=None, right_ylim=None, legend="best", columns=1):
    """Return (figure, primary axis). Optional right axis is figure.axes[1].

    Limits are in data units. Use legend=None for a self-explanatory single curve.
    An explicit legend position must also clear the data.
    """
    if not curves or not xlabel or not ylabel:
        raise ValueError("Provide primary curves and both axis labels")
    if bool(right) != bool(right_ylabel) or (right_ylim is not None and not right):
        raise ValueError("A right axis needs both curves and its own label")
    with mpl.rc_context(get_preset("gong2024")):
        fig, ax = plt.subplots()
        fig._gong2024 = True
        try:
            fig.subplots_adjust(left=0.145, bottom=0.17, top=0.955,
                                right=0.855 if right else 0.96)
            ax.set_xlabel(xlabel)
            axes = [ax]
            if right:
                second = ax.twinx()
                axes.append(second)
                ax.spines["right"].set_visible(False)
                for side in ("left", "bottom", "top"):
                    second.spines[side].set_visible(False)
                second.tick_params(axis="y", which="both", left=False, right=True)
                ax.tick_params(axis="y", which="both", left=True, right=False)

            lines = []
            for i, axis in enumerate(axes):
                group = right if i else curves
                for curve in group:
                    lines.append(_line(axis, curve, len(lines)))
                group_colors = {line.get_color() for line in axis.lines}
                color = lines[-1].get_color() if right and len(group_colors) == 1 else "black"
                axis.set_ylabel(right_ylabel if i else ylabel, color=color)
                axis.spines["right" if i else "left"].set_color(color)
                axis.tick_params(axis="y", which="both", colors=color)
                axis.yaxis.set_major_locator(MaxNLocator(nbins=6, min_n_ticks=4))
                axis.yaxis.set_minor_locator(AutoMinorLocator(2))
                axis.margins(y=0.12)
                limits = right_ylim if i else ylim
                if limits is not None:
                    axis.set_ylim(limits)
            ax.xaxis.set_major_locator(MaxNLocator(nbins=7, min_n_ticks=4))
            ax.xaxis.set_minor_locator(AutoMinorLocator(2))
            if xlim is not None:
                ax.set_xlim(xlim)
            fig.tight_layout(pad=0.65)
            fig.canvas.draw()
            for line in lines:
                x, y = line.get_data()
                for values, bounds in ((x, ax.get_xlim()), (y, line.axes.get_ylim())):
                    if np.min(values) < min(bounds) or np.max(values) > max(bounds):
                        raise ValueError("Axis limits would hide data")
            if legend:
                _legend(ax, lines, legend, columns)
            return fig, ax
        except Exception:
            plt.close(fig)
            raise


def save_single(fig, stem, formats=("png", "svg")):
    """Export a physical 6.4 × 4.4 in canvas without overwriting prior files."""
    stem = Path(stem)
    if (not formats or len(set(formats)) != len(formats)
            or not set(formats) <= {"png", "pdf", "svg"}):
        raise ValueError("Choose unique formats from png, svg and pdf")
    paths = [stem.parent / (stem.name + "." + fmt) for fmt in formats]
    for path in paths:
        if path.exists():
            raise FileExistsError(path)
    stem.parent.mkdir(parents=True, exist_ok=True)
    with mpl.rc_context(get_preset("gong2024")):
        for path, fmt in zip(paths, formats):
            with path.open("xb") as out:
                fig.savefig(out, format=fmt)
    return paths
