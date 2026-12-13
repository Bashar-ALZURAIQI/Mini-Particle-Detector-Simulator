"""Descriptive statistics for paired benchmark records."""

from collections import defaultdict
from dataclasses import dataclass

import numpy as np

from .benchmark import Measurement


@dataclass(frozen=True)
class TimingStats:
    count: int
    min_ms: float
    max_ms: float
    mean_ms: float
    median_ms: float
    std_ms: float
    iqr_ms: float
    signals_per_second: float


@dataclass(frozen=True)
class Comparison:
    size: int
    python: TimingStats
    numpy: TimingStats
    speedup: float
    reduction_percent: float
    equivalent: bool


def timing_stats(size: int, durations_ns: list[int]) -> TimingStats:
    """Use population standard deviation and linearly interpolated quartiles."""
    if not durations_ns or any(type(t) is not int or t <= 0 for t in durations_ns):
        raise ValueError("Expected one or more positive integer nanosecond durations")
    ms = np.asarray(durations_ns, dtype=np.float64) / 1_000_000
    q1, median, q3 = np.percentile(ms, [25, 50, 75], method="linear").tolist()
    return TimingStats(
        count=len(ms), min_ms=float(ms.min()), max_ms=float(ms.max()),
        mean_ms=float(ms.mean()), median_ms=median, std_ms=float(ms.std(ddof=0)),
        iqr_ms=q3 - q1, signals_per_second=size * 1000 / median,
    )


def summarize(records: list[Measurement]) -> list[Comparison]:
    """Compare paired repetitions from a single experiment configuration."""
    if not records:
        raise ValueError("No benchmark measurements")
    groups = defaultdict(lambda: {"Python": {}, "NumPy": {}})
    first = records[0]
    for row in records:
        if (row.seed, row.min_intensity, row.max_noise) != (
            first.seed, first.min_intensity, first.max_noise
        ):
            raise ValueError("Cannot mix experiment settings")
        group = groups[row.size]
        if not row.equivalent or row.algorithm not in group:
            raise ValueError("Unverified or unknown classifier")
        samples = group[row.algorithm]
        if row.repetition in samples:
            raise ValueError("Duplicate measurement")
        samples[row.repetition] = row.elapsed_ns

    comparisons = []
    for size, group in groups.items():
        if group["Python"].keys() != group["NumPy"].keys():
            raise ValueError("Incomplete measurement pairs")
        python = timing_stats(size, list(group["Python"].values()))
        numpy = timing_stats(size, list(group["NumPy"].values()))
        comparisons.append(Comparison(
            size, python, numpy, python.median_ms / numpy.median_ms,
            100 * (1 - numpy.median_ms / python.median_ms), True,
        ))
    return comparisons
