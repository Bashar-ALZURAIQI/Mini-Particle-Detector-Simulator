import csv
import json
from dataclasses import replace

import pytest

from src.baseline import BenchmarkRun, EVIDENCE, load_baseline
from src.benchmark import BenchmarkConfig, run_benchmark
from src.config import ExperimentConfig
from src.environment import capture_environment
from src.exporter import write_data
from src.simulator import run_simulation
from src.statistics import summarize


@pytest.mark.parametrize("config", [
    ExperimentConfig(), ExperimentConfig(300, 123, 34.5, 60),
    ExperimentConfig(1, 42, 0, 100), ExperimentConfig(1, 42, 0, 0),
])
def test_simulation_files(tmp_path, config):
    result = run_simulation(config)
    result.environment.update(username="private", hostname="private")
    write_data(result, tmp_path)
    assert "private" not in (tmp_path / "environment.json").read_text()
    info = json.loads((tmp_path / "experiment_config.json").read_text())
    assert info["experiment_id"] == result.identity.experiment_id
    assert ExperimentConfig(**info["configuration"]) == config
    summary = json.loads((tmp_path / "simulation_summary.json").read_text())
    assert summary["accepted"] == result.accepted
    assert summary["rejected"] + result.accepted == config.count
    assert summary["acceptance_percentage"] == result.acceptance_percentage
    with (tmp_path / "raw_signals.csv").open() as a, (tmp_path / "classified_signals.csv").open() as b:
        raw, classified = csv.reader(a), csv.reader(b)
        assert next(raw) == ["signal_id", "intensity", "noise"]
        assert next(classified) == ["signal_id", "intensity", "noise", "python_accepted",
                                    "numpy_accepted", "decision"]
        for i, (x, y) in enumerate(zip(raw, classified, strict=True)):
            assert x == y[:3] == [str(i+1), str(result.signals.intensity[i]), str(result.signals.noise[i])]
            assert y[3:] == [str(result.loop_mask[i]), str(result.vectorized_mask[i]),
                              "Accepted" if result.loop_mask[i] else "Rejected"]
        assert i + 1 == config.count


def test_invalid_results(tmp_path):
    run = run_simulation()
    for bad in (None, replace(run, signals=None), replace(run, accepted=0),
                replace(run, vectorized_mask=~run.loop_mask), replace(run, equivalent=False)):
        with pytest.raises((ValueError, RuntimeError)):
            write_data(bad, tmp_path)
    run.signals.ids[20] = 3
    with pytest.raises(ValueError):
        write_data(run, tmp_path)


def test_published_exact_records(tmp_path):
    run = load_baseline()
    assert run.identity == load_baseline().identity
    write_data(run, tmp_path)
    for name in ("benchmark_raw.csv", "benchmark_summary.csv"):
        assert (tmp_path / name).read_text() == (EVIDENCE / name).read_text()


def test_live(tmp_path):
    c = BenchmarkConfig((100, 200), 2, 0)
    env = capture_environment(c)
    rows = run_benchmark(c)
    run = BenchmarkRun(c, rows, summarize(rows), env)
    assert run.identity.source == "live"
    with pytest.raises(ValueError):
        write_data(replace(run, records=rows[:-1]), tmp_path)
    with pytest.raises(ValueError):
        write_data(replace(run, comparisons=[]), tmp_path)
    write_data(run, tmp_path)
    with (tmp_path / "benchmark_raw.csv").open() as f:
        assert [int(r["elapsed_ns"]) for r in csv.DictReader(f)] == [r.elapsed_ns for r in rows]
