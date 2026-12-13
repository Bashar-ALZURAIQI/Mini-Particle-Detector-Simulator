"""Read the published benchmark without writing to the evidence directory."""

import csv
import json
from dataclasses import asdict, dataclass, field
from math import isclose
from pathlib import Path

from .benchmark import BenchmarkConfig, Measurement
from .statistics import Comparison, summarize
from .identity import Identity, completed, published

EVIDENCE = Path(__file__).resolve().parents[1] / "docs" / "evidence"


@dataclass(frozen=True)
class BenchmarkRun:
    config: BenchmarkConfig
    records: list[Measurement]
    comparisons: list[Comparison]
    environment: dict
    identity: Identity = field(default_factory=lambda: completed("benchmark"))


def load_baseline(directory: Path = EVIDENCE) -> BenchmarkRun:
    try:
        environment = json.loads((directory / "environment.json").read_text(encoding="utf-8"))
        config = BenchmarkConfig(**environment["configuration"])
        if config != BenchmarkConfig() or not environment["timestamp_utc"].startswith("2026-12-13"):
            raise ValueError("Unexpected baseline")
        with (directory / "benchmark_raw.csv").open(encoding="utf-8") as file:
            rows = list(csv.DictReader(file))
        records = []
        for index, row in enumerate(rows):
            group, position = divmod(index, 2 * config.repetitions)
            expected = Measurement(
                config.sizes[group], ("Python", "NumPy", "NumPy", "Python")[position % 4],
                position // 2 + 1, position % 2 + 1, int(row["elapsed_ns"]),
                config.seed, config.min_intensity, config.max_noise, True,
            )
            if row != {key: str(value) for key, value in asdict(expected).items()}:
                raise ValueError("Unexpected measurement")
            records.append(expected)
        if len(records) != len(config.sizes) * 2 * config.repetitions:
            raise ValueError("Incomplete run")
        comparisons = summarize(records)
        with (directory / "benchmark_summary.csv").open(encoding="utf-8") as file:
            summary = list(csv.DictReader(file))
        if len(summary) != 2 * len(comparisons):
            raise ValueError("Incomplete summary")
        for index, row in enumerate(summary):
            item = comparisons[index // 2]
            name, stats = ("NumPy", item.numpy) if index % 2 else ("Python", item.python)
            metrics = dict(size=item.size, **asdict(stats), speedup=item.speedup,
                           reduction_percent=item.reduction_percent)
            if (row["algorithm"] != name or row["equivalent"] != "True" or
                    any(not isclose(float(row[k]), v) for k, v in metrics.items())):
                raise ValueError("Inconsistent summary")
        return BenchmarkRun(config, records, comparisons, environment, published(records))
    except (OSError, ValueError, KeyError, IndexError, TypeError, AttributeError,
            OverflowError, csv.Error) as exc:
        raise ValueError("Published evidence is missing or inconsistent. Check docs/evidence.") from exc
