import csv
import json
import sys
from datetime import datetime

import numpy as np
import pytest

from src.__main__ import main
from src.benchmark import BenchmarkConfig
from src.environment import capture_environment


def test_metadata():
    config = BenchmarkConfig((100,), 2, 0, 8, 65, 10)
    info = capture_environment(config)
    assert set(info) == {"timestamp_utc", "os", "cpu", "logical_cpus", "installed_ram_gib",
                         "python", "packages", "timer", "configuration"}
    assert datetime.fromisoformat(info["timestamp_utc"]).utcoffset().total_seconds() == 0
    assert info["timer"]["monotonic"] and info["timer"]["resolution"] > 0
    assert info["packages"]["numpy"] == np.__version__
    assert BenchmarkConfig(**info["configuration"]) == config


def test_cli_evidence(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", [
        "src", "--benchmark", "--sizes", "100", "500", "--repetitions", "2",
        "--warmups", "0", "--save-evidence", "--seed", "19",
    ])
    main()
    assert "8 timed measurements" in capsys.readouterr().out
    directory = tmp_path / "results"
    with (directory / "benchmark_raw.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == 8
    assert all(int(r["elapsed_ns"]) > 0 and r["equivalent"] == "True" for r in rows)
    with (directory / "benchmark_summary.csv").open() as stream:
        summary = list(csv.DictReader(stream))
    assert len(summary) == 4 and all(r["count"] == "2" for r in summary)
    info = json.loads((directory / "environment.json").read_text())
    assert info["configuration"]["seed"] == 19


def test_default_cli(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["src"])
    main()
    output = capsys.readouterr().out
    assert "Accepted: 621" in output and "Rejected: 9,379" in output


@pytest.mark.parametrize("args", [
    ["--sizes", "5"], ["--benchmark", "--count", "1"], ["--benchmark", "--warmups", "-1"],
])
def test_bad_arguments(monkeypatch, args):
    monkeypatch.setattr(sys, "argv", ["src", *args])
    with pytest.raises(SystemExit) as error:
        main()
    assert error.value.code == 2
