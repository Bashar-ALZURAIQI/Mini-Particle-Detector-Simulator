"""Serialize completed experiments without generating signals or collecting timings."""

import csv
import json
from dataclasses import asdict
from pathlib import Path

import numpy as np

from .baseline import BenchmarkRun
from .evidence import save_evidence
from .simulator import SimulationResult
from .statistics import summarize
from .validation import validate_inputs, verify_equivalence

Experiment = SimulationResult | BenchmarkRun
RAW = ("signal_id", "intensity", "noise")
CLASSIFIED = (*RAW, "python_accepted", "numpy_accepted", "decision")


def write_json(path: Path, data: dict) -> None:
    with path.open("x", encoding="utf-8", newline="\n") as file:
        json.dump(data, file, indent=2, allow_nan=False)
        file.write("\n")


def _environment(run: Experiment) -> dict:
    source = run.environment
    config = asdict(run.config)
    if json.dumps(source.get("configuration"), sort_keys=True) != json.dumps(config, sort_keys=True):
        raise ValueError("Environment configuration does not match this run")
    try:
        clean = {k: source[k] for k in ("timestamp_utc", "os", "cpu", "logical_cpus",
                                        "installed_ram_gib", "python")}
        clean["packages"] = {k: source["packages"][k] for k in
                             ("numpy", "pandas", "matplotlib", "streamlit", "pytest")}
        clean["timer"] = {k: source["timer"][k] for k in
                          ("name", "implementation", "resolution", "adjustable", "monotonic")}
    except (KeyError, TypeError) as exc:
        raise ValueError("Incomplete environment") from exc
    clean["configuration"] = config
    return clean


def _check_simulation(run: SimulationResult) -> None:
    data, c = run.signals, run.config
    if data is None or not run.equivalent:
        raise ValueError("A complete verified simulation is required")
    validate_inputs(data.intensity, data.noise, c.min_intensity, c.max_noise)
    verify_equivalence(run.loop_mask, run.vectorized_mask, c.count)
    if (data.ids.shape != (c.count,) or data.ids.dtype != np.int32
            or data.intensity.size != c.count or data.intensity.dtype != np.uint8
            or data.noise.dtype != np.uint8 or data.ids[0] != 1
            or not np.all(np.diff(data.ids) == 1)
            or np.count_nonzero(run.loop_mask) != run.accepted):
        raise ValueError("Incomplete or misaligned simulation data")
    # Check both directions of the threshold invariant without invoking either kernel.
    if np.any(run.loop_mask != ((data.intensity >= c.min_intensity) & (data.noise < c.max_noise))):
        raise ValueError("Decisions are inconsistent with the measurements")


def _check_benchmark(run: BenchmarkRun) -> None:
    c = run.config
    if len(run.records) != 2 * len(c.sizes) * c.repetitions:
        raise ValueError("Incomplete benchmark")
    for i, row in enumerate(run.records):
        group, position = divmod(i, c.repetitions * 2)
        expected = ("Python", "NumPy", "NumPy", "Python")[position % 4]
        if (row.size != c.sizes[group] or row.algorithm != expected
                or row.repetition != position // 2 + 1 or row.order != position % 2 + 1
                or row.seed != c.seed or row.min_intensity != c.min_intensity
                or row.max_noise != c.max_noise or not row.equivalent
                or row.elapsed_ms != row.elapsed_ns / 1_000_000):
            raise ValueError("Benchmark record does not match its configuration or schedule")
    if summarize(run.records) != run.comparisons:
        raise ValueError("Benchmark statistics do not match recorded observations")


def _signal_files(run: SimulationResult, folder: Path) -> None:
    data = run.signals
    with (folder / "raw_signals.csv").open("x", newline="", encoding="utf-8") as raw, (
        folder / "classified_signals.csv"
    ).open("x", newline="", encoding="utf-8") as classified:
        a = csv.writer(raw, lineterminator="\n")
        b = csv.writer(classified, lineterminator="\n")
        a.writerow(RAW)
        b.writerow(CLASSIFIED)
        for start in range(0, run.total, 8192):
            part = slice(start, start + 8192)
            columns = (data.ids, data.intensity, data.noise, run.loop_mask, run.vectorized_mask)
            for i, x, y, py, vec in zip(*(v[part].tolist() for v in columns), strict=True):
                a.writerow((i, x, y))
                b.writerow((i, x, y, py, vec, "Accepted" if py else "Rejected"))
    write_json(folder / "simulation_summary.json", {
        **asdict(run.config), "accepted": run.accepted, "rejected": run.rejected,
        "acceptance_percentage": run.acceptance_percentage,
        "rejection_percentage": run.rejection_percentage, "equivalent": run.equivalent,
    })


def write_data(run: Experiment, folder: Path) -> None:
    """Write into an empty staging directory only."""
    if not isinstance(run, (SimulationResult, BenchmarkRun)):
        raise ValueError("Choose a completed experiment")
    if any(folder.iterdir()):
        raise FileExistsError("Export staging directory must be empty")
    simulation = isinstance(run, SimulationResult)
    if simulation:
        _check_simulation(run)
    else:
        _check_benchmark(run)
    environment = _environment(run)
    write_json(folder / "experiment_config.json", {
        **asdict(run.identity), "configuration": asdict(run.config),
    })
    if simulation:
        _signal_files(run, folder)
        write_json(folder / "environment.json", environment)
    else:
        save_evidence(run.records, run.comparisons, environment, folder)
