"""Standalone Matplotlib figures. No pyplot figure registry or UI dependency."""

from threading import RLock

import numpy as np
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle

from .analysis import sample_indices
from .simulator import SimulationResult

ACCEPT, REJECT = "#007563", "#AC4930"
PYTHON, NUMPY = "#5145A6", "#006A96"
INK = "#172F47"
PLOT_LOCK = RLock()


def _axes(title, xlabel, ylabel):
    fig = Figure(figsize=(6.8, 4.2), layout="constrained")
    ax = fig.subplots()
    ax.set_title(title, loc="left", color=INK, fontsize=14, weight="bold", pad=14)
    ax.set(xlabel=xlabel, ylabel=ylabel)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=6, colors=INK)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#E2E9F0")
    return fig, ax


def distribution(result: SimulationResult) -> Figure:
    fig, ax = _axes("Classification decisions", "Decision", "Signals")
    bars = ax.bar(["Accepted", "Rejected"], [result.accepted, result.rejected],
                  width=.52, color=[ACCEPT, REJECT])
    ax.bar_label(bars, labels=[f"{v:,}" for v in (result.accepted, result.rejected)], padding=5)
    ax.margins(y=.18)
    return fig


def histogram(result: SimulationResult, field: str) -> Figure:
    if field == "Intensity":
        values, threshold, op, style = result.signals.intensity, result.config.min_intensity, "≥", "-"
    elif field == "Noise":
        values, threshold, op, style = result.signals.noise, result.config.max_noise, "<", "--"
    else:
        raise ValueError("Expected Intensity or Noise")
    fig, ax = _axes(f"{field} distribution", f"{field} (synthetic units)", "Signals")
    ax.bar(np.arange(101), np.bincount(values, minlength=101), width=.86, color=NUMPY)
    ax.axvline(threshold, ls=style, color=REJECT, lw=2, label=f"{field} {op} {threshold:g}")
    ax.set_xlim(-2, 102)
    ax.margins(y=.26)
    ax.legend(loc="upper right", frameon=False)
    return fig


def scatter(result: SimulationResult) -> Figure:
    fig, ax = _axes("Signal selection", "Intensity (synthetic units)", "Noise (synthetic units)")
    c, data = result.config, result.signals
    x, y = c.min_intensity, c.max_noise
    ax.add_patch(Rectangle((x, 0), 100-x, y, facecolor=ACCEPT, alpha=.14))
    ax.axvline(x, color=INK, lw=1.5)
    ax.axhline(y, color=INK, lw=1.5, ls="--")
    indices = sample_indices(result)
    for decision, label, color, marker in (
        (False, "Rejected", REJECT, "x"), (True, "Accepted", ACCEPT, "o")
    ):
        subset = indices[result.loop_mask[indices] == decision]
        ax.scatter(data.intensity[subset], data.noise[subset], marker=marker,
                   s=16, alpha=.75, linewidths=.9, color=color, label=label)
    ax.set(xlim=(-2, 102), ylim=(-2, 102))
    ax.legend(loc="lower right", bbox_to_anchor=(1, 1.02), ncols=2, frameon=False,
              fontsize=9, handlelength=1, handletextpad=.4, columnspacing=1)
    return fig


def _performance(title, ylabel, comparisons):
    fig, ax = _axes(title, "Dataset size (signals)", ylabel)
    positions = np.arange(len(comparisons))
    ax.set_xticks(positions, [f"{c.size:,}" for c in comparisons],
                  rotation=25 if len(comparisons) > 4 else 0)
    if not comparisons:
        ax.text(.5, .5, "No measurements available", ha="center")
    return fig, ax, positions


def medians(comparisons) -> Figure:
    fig, ax, pos = _performance("Median classification time", "Time (ms, log scale)", comparisons)
    if comparisons:
        ax.set_yscale("log")
        ax.plot(pos, [c.python.median_ms for c in comparisons], "o-", color=PYTHON, label="Python")
        ax.plot(pos, [c.numpy.median_ms for c in comparisons], "s--", color=NUMPY, label="NumPy")
        ax.legend(frameon=False)
    return fig


def speedup(comparisons) -> Figure:
    fig, ax, pos = _performance("NumPy speedup", "Python / NumPy median (×)", comparisons)
    if comparisons:
        bars = ax.bar(pos, [c.speedup for c in comparisons], width=.55, color=NUMPY)
        ax.axhline(1, color=INK, ls="--", lw=1)
        ax.bar_label(bars, fmt="%.2f×", padding=4)
        ax.margins(y=.2)
    return fig


def variability(comparisons, records) -> Figure:
    fig, ax, pos = _performance("Timing variability", "Time (ms, log scale)", comparisons)
    if comparisons:
        ax.set_yscale("log")
        for name, offset, color, hatch in (("Python", -.16, PYTHON, ""), ("NumPy", .16, NUMPY, "//")):
            values = [[r.elapsed_ms for r in records if r.size == c.size and r.algorithm == name]
                      for c in comparisons]
            ax.boxplot(values, positions=pos + offset, widths=.25, patch_artist=True,
                       manage_ticks=False, label=name, boxprops=dict(facecolor=color, hatch=hatch),
                       medianprops=dict(color="black", linewidth=1.6))
        ax.set_xlim(-.6, len(pos)-.4)
        ax.legend(frameon=False)
    return fig
