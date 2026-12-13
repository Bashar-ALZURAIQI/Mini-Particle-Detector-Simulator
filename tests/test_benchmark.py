from unittest.mock import Mock

import numpy as np
import pytest

from src import benchmark as bench
from src.benchmark import BenchmarkConfig, run_benchmark


@pytest.mark.parametrize("kwargs", [
    {"sizes": ()}, {"sizes": (1, 1)}, {"sizes": (0,)}, {"sizes": (1_000_001,)},
    {"sizes": (True,)}, {"repetitions": 0}, {"repetitions": 1.5},
    {"warmups": -1}, {"warmups": False}, {"seed": -1},
    {"min_intensity": np.nan}, {"max_noise": 101},
])
def test_invalid_config(kwargs):
    with pytest.raises((TypeError, ValueError)):
        BenchmarkConfig(**kwargs)


def test_timing_boundaries_and_order(monkeypatch):
    events = []
    ticks = iter(range(0, 16_000, 1000))

    def clock():
        events.append("tick")
        return next(ticks)

    def spy(name, function):
        def call(*args):
            events.append(name)
            return function(*args)
        return call

    generate = Mock(wraps=bench.generate_signals)
    monkeypatch.setattr(bench, "generate_signals", generate)
    monkeypatch.setattr(bench.time, "perf_counter_ns", clock)
    for name in ("classify_loop", "classify_vectorized", "verify_equivalence"):
        monkeypatch.setattr(bench, name, spy(name, getattr(bench, name)))
    rows = run_benchmark(BenchmarkConfig((5, 12), 2, 1, 7, 50, 30))
    assert generate.call_count == 2
    assert len(rows) == 8
    loop, vector, check = "classify_loop", "classify_vectorized", "verify_equivalence"
    assert events == [
        loop, vector, check, loop, check, vector, check,
        "tick", loop, "tick", "tick", vector, "tick", check, check,
        "tick", vector, "tick", "tick", loop, "tick", check, check,
    ] * 2
    assert [(r.size, r.algorithm, r.repetition, r.order) for r in rows] == [
        (n, name, rep, order) for n in (5, 12) for rep, order, name in
        [(1, 1, "Python"), (1, 2, "NumPy"), (2, 1, "NumPy"), (2, 2, "Python")]
    ]
    for row in rows:
        assert row.equivalent and row.elapsed_ns == 1000 and row.elapsed_ms == 0.001
        assert (row.seed, row.min_intensity, row.max_noise) == (7, 50, 30)


@pytest.mark.parametrize("duration", [0, -1, 1.5, np.nan])
def test_invalid_timer(monkeypatch, duration):
    ticks = iter([0, duration, 10, 20])
    monkeypatch.setattr(bench.time, "perf_counter_ns", lambda: next(ticks))
    with pytest.raises(ValueError, match="positive"):
        run_benchmark(BenchmarkConfig((5,), 1, 0))


@pytest.mark.parametrize("bad_call", [1, 2, 3])
def test_disagreement_at_each_stage(monkeypatch, bad_call):
    masks = [np.zeros(5, dtype=bool) for _ in range(3)]
    masks[bad_call - 1][1] = True
    monkeypatch.setattr(bench, "classify_vectorized", Mock(side_effect=masks))
    with pytest.raises(RuntimeError, match="signal ID 2"):
        run_benchmark(BenchmarkConfig((5,), 1, 1, max_noise=0))
