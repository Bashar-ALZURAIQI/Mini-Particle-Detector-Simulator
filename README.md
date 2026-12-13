# Mini Particle Detector Simulator

An educational project for comparing how a Python loop and NumPy select signals from synthetic detector readings. The planned dashboard will show which readings pass a configurable rule and how long each implementation takes.

This project does not model real particle physics and has no official CERN affiliation.

- **Developer** Bashar Alzuriqi
- **Supervisor** Aasim
- **Program** Engineering Career Launch Program (ECLP)
- **Target release** v1.0.0

## Run a simulation

From the project root in PowerShell, run the default experiment or supply custom settings.

```powershell
.\.venv\Scripts\python.exe -m src
.\.venv\Scripts\python.exe -m src --count 300 --seed 123 --min-intensity 34.5 --max-noise 60
.\.venv\Scripts\python.exe -m src --help
.\.venv\Scripts\python.exe -m pytest -v
```

The default run generates 10,000 readings with seed 42. A signal passes if intensity is at least 70 and noise is strictly below 20. Both fields are independent uniform integers from 0 through 100. With the pinned dependencies the default run accepted 621 and rejected 9,379. The custom example accepted 130 of 300.

Choose 1 to 1,000,000 signals, a non-negative integer seed and finite thresholds in [0, 100]. To reproduce the same decisions, keep all four settings and the NumPy version fixed. Each run verifies both Boolean masks in order before reporting counts and percentages.

## Benchmark classification

```powershell
.\.venv\Scripts\python.exe -m src --benchmark
.\.venv\Scripts\python.exe -m src --benchmark --sizes 1000 10000 --repetitions 5
.\.venv\Scripts\python.exe -m src --benchmark --sizes 10000 --warmups 2 --seed 7 --min-intensity 65 --max-noise 25
.\.venv\Scripts\python.exe -m src --benchmark --save-evidence
```

The default run uses 1,000, 10,000, 100,000 and 1,000,000 signals with three warm-ups and 15 timed calls per method per size. Use unique sizes, at least one repetition and zero or more warm-ups. Only `--save-evidence` replaces the local benchmark CSV files and environment JSON under results/.

On the recorded machine the one-million-signal medians were 119.0248 ms for Python and 0.4962 ms for NumPy. See the [methodology and evidence](docs/BENCHMARK_METHODOLOGY.md) for all sizes, variability and hardware context.

## Verify the existing Windows environment

Run these commands from the project root in PowerShell with the existing Python 3.12.5 virtual environment.

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -c "import numpy, pandas, matplotlib, streamlit, pytest"
```

The pinned dependencies are in [requirements.txt](requirements.txt).

## Project guide

- [Requirements](docs/PROJECT_REQUIREMENTS.md) define the selection rule and acceptance criteria.
- [Architecture](docs/ARCHITECTURE.md) describes the planned data flow.
- [Roadmap](docs/ROADMAP.md) lists deliverables by phase.
- [Progress](PROGRESS.md) records verification and next steps.
- [Changelog](CHANGELOG.md) tracks changes toward release.
