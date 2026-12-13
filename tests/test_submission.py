"""Check the actual published submission and replay against the pinned generator."""

import csv
import hashlib
import json
import subprocess
import sys

from src.baseline import EVIDENCE
from src.config import ExperimentConfig
from src.simulator import run_simulation


def test_curated_simulation():
    folder = EVIDENCE / "simulation"
    manifest = json.loads((folder / "manifest.json").read_bytes())
    for name, expected in manifest["files"].items():
        data = (folder / name).read_bytes()
        assert len(data) == expected["size"]
        assert hashlib.sha256(data).hexdigest() == expected["sha256"]
    config = json.loads((folder / "experiment_config.json").read_bytes())
    assert config["experiment_id"] == manifest["experiment_id"]
    assert ExperimentConfig(**config["configuration"]) == ExperimentConfig()
    run = run_simulation()
    assert (run.accepted, run.rejected) == (621, 9379)
    with (folder / "raw_signals.csv").open() as a, (folder / "classified_signals.csv").open() as b:
        for i, raw, classified in zip(range(run.total), csv.DictReader(a), csv.DictReader(b), strict=True):
            assert raw == {"signal_id": str(run.signals.ids[i]),
                           "intensity": str(run.signals.intensity[i]),
                           "noise": str(run.signals.noise[i])}
            assert classified == {**raw, "python_accepted": str(run.loop_mask[i]),
                                  "numpy_accepted": str(run.vectorized_mask[i]),
                                  "decision": "Accepted" if run.loop_mask[i] else "Rejected"}


def test_existing_cli_commands():
    command = [sys.executable, "-m", "src"]
    default = subprocess.check_output(command, text=True)
    assert "Accepted: 621" in default and "Rejected: 9,379" in default
    timing = subprocess.check_output(
        command + ["--benchmark", "--sizes", "1000", "--repetitions", "2"], text=True
    )
    assert "4 timed measurements" in timing and "True" in timing
