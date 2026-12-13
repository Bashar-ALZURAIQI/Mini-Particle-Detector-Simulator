from dataclasses import replace

import numpy as np
import pytest

from src.benchmark import Measurement
from src.statistics import summarize, timing_stats


def test_descriptive_statistics():
    stats = timing_stats(1000, [1_000_000, 2_000_000, 4_000_000, 9_000_000])
    assert (stats.count, stats.min_ms, stats.max_ms) == (4, 1, 9)
    assert stats.mean_ms == 4
    assert stats.median_ms == 3
    assert stats.std_ms == pytest.approx(9.5 ** 0.5)
    assert stats.iqr_ms == 5.25 - 1.75
    assert stats.signals_per_second == pytest.approx(1_000_000 / 3)


@pytest.mark.parametrize("durations", [[], [0], [-2], [np.nan], [np.inf], [True]])
def test_invalid_samples(durations):
    with pytest.raises(ValueError):
        timing_stats(1, durations)


def sample(name, ns):
    return Measurement(100, name, 1, 1 if name == "Python" else 2, ns, 42, 70, 20, True)


@pytest.mark.parametrize("ns, speedup, reduction", [(2, 2, 50), (4, 1, 0), (8, 0.5, -100)])
def test_comparison(ns, speedup, reduction):
    result, = summarize([sample("Python", 4), sample("NumPy", ns)])
    assert result.speedup == speedup
    assert result.reduction_percent == reduction
    assert result.numpy.std_ms == result.numpy.iqr_ms == 0


def test_reject_unpaired_and_unverified():
    a, b = sample("Python", 1), sample("NumPy", 2)
    for rows in ([], [a], [a, a, b], [a, replace(b, equivalent=False)],
                 [a, replace(b, seed=7)], [a, replace(b, repetition=2)]):
        with pytest.raises(ValueError):
            summarize(rows)
