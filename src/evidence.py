"""Write the three Phase 02 evidence files after all measurements finish."""

import csv
import json
from dataclasses import asdict
from pathlib import Path

from .benchmark import Measurement
from .statistics import Comparison


def _write_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def save_evidence(records: list[Measurement], comparisons: list[Comparison],
                  environment: dict, directory: Path = Path("results")) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    summary = []
    for item in comparisons:
        for name, stats in (("Python", item.python), ("NumPy", item.numpy)):
            summary.append({
                "size": item.size, "algorithm": name, **asdict(stats),
                "speedup": item.speedup, "reduction_percent": item.reduction_percent,
                "equivalent": item.equivalent,
            })
    _write_csv(directory / "benchmark_raw.csv", [asdict(row) for row in records])
    _write_csv(directory / "benchmark_summary.csv", summary)
    (directory / "environment.json").write_text(
        json.dumps(environment, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
