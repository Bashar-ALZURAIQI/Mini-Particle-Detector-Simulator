"""Build, verify and preserve experiment packages without extracting archives."""

import csv
import hashlib
import io
import json
import shutil
import tempfile
import zipfile
from dataclasses import asdict
from pathlib import Path
from uuid import UUID

from matplotlib.backends.backend_agg import FigureCanvasAgg

from . import visualization as charts
from .analysis import SCATTER_LIMIT
from .config import ExperimentConfig
from .exporter import CLASSIFIED, RAW, Experiment, write_data, write_json
from .identity import SCHEMA
from .simulator import SimulationResult, run_simulation

ROOT = Path(__file__).resolve().parents[1] / "results" / "experiments"
COMMON = {"REPRODUCE.md", "environment.json", "experiment_config.json"}
SIMULATION = {"raw_signals.csv", "classified_signals.csv", "simulation_summary.json",
              "classification_distribution.png", "intensity_distribution.png",
              "noise_distribution.png", "intensity_vs_noise.png"}
BENCHMARK = {"benchmark_raw.csv", "benchmark_summary.csv", "execution_time_comparison.png",
             "speedup_analysis.png", "timing_variability.png"}


def _figures(run: Experiment, folder: Path) -> None:
    if isinstance(run, SimulationResult):
        jobs = [
            ("classification_distribution", charts.distribution, (run,)),
            ("intensity_distribution", charts.histogram, (run, "Intensity")),
            ("noise_distribution", charts.histogram, (run, "Noise")),
            ("intensity_vs_noise", charts.scatter, (run,)),
        ]
    else:
        jobs = [
            ("execution_time_comparison", charts.medians, (run.comparisons,)),
            ("speedup_analysis", charts.speedup, (run.comparisons,)),
            ("timing_variability", charts.variability, (run.comparisons, run.records)),
        ]
    with charts.PLOT_LOCK:
        for name, builder, args in jobs:
            fig = builder(*args)
            try:
                FigureCanvasAgg(fig)
                fig.savefig(folder / f"{name}.png", dpi=240, facecolor="white")
            finally:
                fig.clear()


def instructions(run: Experiment) -> str:
    c = run.config
    env = run.environment
    python = r".\.venv\Scripts\python.exe"
    if isinstance(run, SimulationResult):
        flags = f"--count {c.count}"
        expected = (f"Expect {run.accepted:,} accepted and {run.rejected:,} rejected. "
                    "Both Boolean masks must agree in ID order. "
                    f"The scatter uses {min(c.count, SCATTER_LIMIT):,} of {c.count:,} readings "
                    "selected deterministically without replacement. CSVs contain every reading.")
    else:
        flags = (f"--benchmark --sizes {' '.join(map(str, c.sizes))} "
                 f"--repetitions {c.repetitions} --warmups {c.warmups}")
        expected = (f"Expect {len(run.records)} timed calls with exact Boolean agreement. "
                    "Timing values vary with hardware, scheduling, cache state, power management "
                    "and software versions. Compare decisions and procedure, not identical times.")
        if run.identity.source == "published":
            expected += " Phase 02 recorded start time only. Completion time is unknown."
    flags += f" --seed {c.seed} --min-intensity {c.min_intensity} --max-noise {c.max_noise}"
    return f"""# Reproduce the {run.identity.source} {run.identity.experiment_type}

Run ID `{run.identity.experiment_id}`. Source revision `{run.identity.revision or 'unavailable'}`.
Use Python {env['python']} and NumPy {env['packages']['numpy']} with this project's pinned requirements.
In PowerShell from the project root, install dependencies only if missing in the virtual environment.

```powershell
{python} -m pip install -r requirements.txt
{python} -m src {flags}
```

Intensity includes its lower bound. Noise excludes its upper bound. {expected}

Use the Phase 04 or later verification utility from the project root.
Replace the example ZIP path with your own. Add --replay for a simulation to compare every
ID, intensity, noise value and both decisions. Verification checks all member sizes and SHA-256
digests against manifest.json. The manifest excludes itself. It does not authenticate the author.

```powershell
{python} -m src.reproducibility experiment.zip
```
"""


def _digest(stream) -> str:
    return hashlib.file_digest(stream, "sha256").hexdigest()


def _file_info(path: Path) -> dict:
    with path.open("rb") as stream:
        return {"size": path.stat().st_size, "sha256": _digest(stream)}


MAX_PACKAGE = 128 * 1024**2
MAX_JSON = 64 * 1024


def _object(archive, name):
    value = json.loads(archive.read(name))
    if not isinstance(value, dict):
        raise ValueError(f"Expected a JSON object in {name}")
    return value


def _replay(archive, config):
    """Explicit replay only. No simulation runs during ordinary export or verification."""
    settings = ExperimentConfig(**config)
    environment = _object(archive, "environment.json")
    if set(config) != set(asdict(settings)) or environment.get("configuration") != config:
        raise ValueError("Replay configuration mismatch")
    result = run_simulation(settings)
    summary = _object(archive, "simulation_summary.json")
    expected = dict(config, accepted=result.accepted, rejected=result.rejected,
                    acceptance_percentage=result.acceptance_percentage,
                    rejection_percentage=result.rejection_percentage, equivalent=True)
    if summary != expected or summary.get("equivalent") is not True:
        raise ValueError("Replay summary mismatch")
    signals = result.signals
    with archive.open("raw_signals.csv") as a, archive.open("classified_signals.csv") as b:
        raw = csv.reader(io.TextIOWrapper(a, encoding="utf-8"), strict=True)
        classified = csv.reader(io.TextIOWrapper(b, encoding="utf-8"), strict=True)
        if next(raw, None) != list(RAW) or next(classified, None) != list(CLASSIFIED):
            raise ValueError("Replay CSV header mismatch")
        for i, x, y in zip(range(result.total), raw, classified, strict=True):
            values = [str(signals.ids[i]), str(signals.intensity[i]), str(signals.noise[i])]
            decision = "Accepted" if result.loop_mask[i] else "Rejected"
            if x != values or y != values + [str(result.loop_mask[i]), str(result.vectorized_mask[i]), decision]:
                raise ValueError(f"Replay mismatch at signal {i + 1}")


def verify_archive(path: Path, replay: bool = False) -> dict:
    """Read every member in full (including ZIP CRC checks). Never extract files."""
    if path.stat().st_size > MAX_PACKAGE:
        raise ValueError("Archive exceeds the supported size")
    try:
        return _verify(path, replay)
    except (KeyError, TypeError, AttributeError, RecursionError, csv.Error, OverflowError) as exc:
        raise ValueError("Malformed experiment package") from exc


def _verify(path: Path, replay: bool) -> dict:
    with zipfile.ZipFile(path) as archive:
        entries = archive.infolist()
        if (len(entries) > 11 or sum(e.file_size for e in entries) > MAX_PACKAGE
                or any(e.filename.endswith(".json") and e.file_size > MAX_JSON for e in entries)):
            raise ValueError("Package exceeds verification limits")
        manifest = _object(archive, "manifest.json")
        UUID(manifest["experiment_id"])
        if not isinstance(manifest["files"], dict):
            raise ValueError("Invalid file inventory")
        kind = manifest["experiment_type"]
        names = COMMON | {"simulation": SIMULATION, "benchmark": BENCHMARK}[kind]
        members = archive.namelist()
        if (manifest["schema_version"] != SCHEMA or set(manifest["files"]) != names
                or set(members) != names | {"manifest.json"} or len(members) != len(names) + 1):
            raise ValueError("Unexpected package contents or schema")
        config = _object(archive, "experiment_config.json")
        if not isinstance(config.get("configuration"), dict):
            raise ValueError("Missing experiment configuration")
        if {k: v for k, v in config.items() if k != "configuration"} != {
            k: v for k, v in manifest.items() if k != "files"
        }:
            raise ValueError("Experiment identity mismatch")
        for name, expected in manifest["files"].items():
            with archive.open(name) as stream:
                if (type(expected["size"]) is not int
                        or archive.getinfo(name).file_size != expected["size"]
                        or _digest(stream) != expected["sha256"]):
                    raise ValueError(f"Integrity check failed for {name}")
        if replay:
            if kind != "simulation":
                raise ValueError("Replay requires a simulation")
            _replay(archive, config["configuration"])
        return manifest


def prepare(run: Experiment, folder: Path) -> Path:
    """Build in a private, empty work directory and return only a verified ZIP."""
    write_data(run, folder)
    _figures(run, folder)
    (folder / "REPRODUCE.md").write_bytes(instructions(run).encode("utf-8"))
    files = {p.name: _file_info(p) for p in sorted(folder.iterdir())}
    write_json(folder / "manifest.json", {**asdict(run.identity), "files": files})
    path = folder / "experiment.zip"
    with zipfile.ZipFile(path, "x", zipfile.ZIP_DEFLATED, compresslevel=5) as archive:
        for name in [*files, "manifest.json"]:
            archive.write(folder / name, arcname=name)
    verify_archive(path)
    return path


def save_locally(path: Path, root: Path = ROOT) -> Path:
    """Publish verified copies in one rename. Existing IDs are never replaced."""
    manifest = verify_archive(path)
    target = root / f"{manifest['experiment_type']}-{UUID(manifest['experiment_id'])}"
    root.mkdir(parents=True, exist_ok=True)
    if target.exists():
        raise FileExistsError("This experiment is already saved. Existing files were left unchanged.")
    with tempfile.TemporaryDirectory(dir=root, prefix=".saving-") as work:
        staged = Path(work) / "package"
        staged.mkdir()
        for name in [*manifest["files"], "manifest.json", "experiment.zip"]:
            shutil.copyfile(path.parent / name, staged / name)
        if verify_archive(staged / "experiment.zip") != manifest or (
            json.loads((staged / "manifest.json").read_bytes()) != manifest
        ):
            raise ValueError("Staged manifest mismatch")
        for name, expected in manifest["files"].items():
            if _file_info(staged / name) != expected:
                raise ValueError("Staged data mismatch")
        staged.rename(target)
    return target


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Verify a local experiment ZIP without extraction")
    parser.add_argument("archive", type=Path)
    parser.add_argument("--replay", action="store_true", help="Regenerate and compare simulation rows")
    args = parser.parse_args()
    try:
        info = verify_archive(args.archive, args.replay)
    except (ValueError, KeyError, OSError, zipfile.BadZipFile, RuntimeError) as error:
        parser.error(str(error))
    print("Verified", info["experiment_id"], "including simulation replay" if args.replay else "")
