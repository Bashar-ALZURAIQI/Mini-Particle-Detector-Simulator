import hashlib
import json
import zipfile

import pytest

from src.baseline import BenchmarkRun, load_baseline
from src.benchmark import BenchmarkConfig, run_benchmark
from src.config import ExperimentConfig
from src.environment import capture_environment
from src.reproducibility import prepare, save_locally, verify_archive
from src.simulator import run_simulation
from src.statistics import summarize


@pytest.mark.parametrize("config", [ExperimentConfig(), ExperimentConfig(300, 123, 34.5, 60)])
def test_replay_and_stable_identity(tmp_path, config):
    run = run_simulation(config)
    assert run.identity != run_simulation(config).identity
    for subdir in ("first", "second"):
        folder = tmp_path / subdir
        folder.mkdir()
        path = prepare(run, folder)
        manifest = verify_archive(path, replay=True)
        assert manifest["experiment_id"] == run.identity.experiment_id
        assert manifest["completed_utc"] == run.identity.completed_utc
        with zipfile.ZipFile(path) as archive:
            assert archive.testzip() is None
            assert len(archive.namelist()) == 11
            for name, info in manifest["files"].items():
                data = archive.read(name)
                assert len(data) == info["size"]
                assert hashlib.sha256(data).hexdigest() == info["sha256"]
                if name.endswith(".png"):
                    assert data.startswith(b"\x89PNG")
        summary = json.loads((folder / "simulation_summary.json").read_text())
        assert summary["accepted"] == (621 if config.count == 10000 else 130)


def test_million_export(tmp_path):
    run = run_simulation(ExperimentConfig(1_000_000))
    path = prepare(run, tmp_path)
    with zipfile.ZipFile(path) as archive:
        for name in ("raw_signals.csv", "classified_signals.csv"):
            with archive.open(name) as file:
                assert sum(1 for _ in file) == 1_000_001


@pytest.mark.parametrize("published", [True, False])
def test_benchmark_packages(tmp_path, published):
    if published:
        run = load_baseline()
    else:
        config = BenchmarkConfig((1000, 10000), 3, 1)
        env = capture_environment(config)
        records = run_benchmark(config)
        run = BenchmarkRun(config, records, summarize(records), env)
    path = prepare(run, tmp_path)
    assert verify_archive(path)["source"] == ("published" if published else "live")
    with zipfile.ZipFile(path) as archive:
        assert len(archive.namelist()) == 9
        assert len(archive.read("benchmark_raw.csv").splitlines()) == (121 if published else 13)


def test_save_and_tampering(tmp_path, monkeypatch):
    path = prepare(load_baseline(), tmp_path)
    root = tmp_path / "saved"
    target = save_locally(path, root)
    assert verify_archive(target / path.name) == verify_archive(path)
    with pytest.raises(FileExistsError):
        save_locally(path, root)
    with zipfile.ZipFile(path) as original, zipfile.ZipFile(tmp_path / "bad.zip", "w") as bad:
        for name in original.namelist():
            data = original.read(name)
            bad.writestr(name, b"x" * len(data) if name == "benchmark_raw.csv" else data)
    with pytest.raises(ValueError, match="Integrity"):
        verify_archive(tmp_path / "bad.zip")

    def full(*args):
        raise OSError("Disk full")

    monkeypatch.setattr("src.reproducibility.shutil.copyfile", full)
    with pytest.raises(OSError):
        save_locally(path, tmp_path / "failed")
    assert not list((tmp_path / "failed").iterdir())
