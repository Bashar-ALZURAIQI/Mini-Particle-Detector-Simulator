# Mini Particle Detector Simulator

[![Quality checks](https://github.com/Bashar-ALZURAIQI/Mini-Particle-Detector-Simulator/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Bashar-ALZURAIQI/Mini-Particle-Detector-Simulator/actions/workflows/ci.yml)

Explore synthetic signal selection in an interactive Streamlit dashboard. Compare a Python loop and NumPy using verified Boolean decisions and measured classification times.

This project does not model real particle physics and has no official CERN affiliation.

- **Developer** Bashar Alzuriqi
- **Supervisor** Aasim
- **Program** Engineering Career Launch Program (ECLP)
- **Target release** v1.0.0 prepared for review. Publication awaits approval. The developer still needs to record the demonstration.

## Review the project

[Technical report](delivery/Mini_Particle_Detector_Technical_Report.pdf) · [Presentation](delivery/Mini_Particle_Detector_Presentation.pptx) · [Submission guide](delivery/SUBMISSION_README.md) · [Release notes](docs/RELEASE_NOTES.md)

The CLI and six Streamlit pages share one simulation core. A seeded generator supplies aligned arrays to two independent classifiers. Exact mask checks precede reporting. A separate benchmark measures classifier calls. Seven charts and verified export packages make runs available for analysis and replay. See the [expanded report](docs/TECHNICAL_REPORT.md).

## Windows setup

For an extracted submission, skip the clone and directory change and start in the folder containing app.py.

Install Python 3.12 and, for cloning, Git. Use PowerShell from the project root after cloning or extracting. Skip environment creation in an existing configured workspace.

```powershell
git clone https://github.com/Bashar-ALZURAIQI/Mini-Particle-Detector-Simulator.git
Set-Location Mini-Particle-Detector-Simulator
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest -q
```

The [test report](docs/TEST_REPORT.md) describes the isolated installation and GitHub Actions runs. See the [quality audit](docs/QUALITY_ASSURANCE.md) and [acceptance checklist](docs/ACCEPTANCE_CHECKLIST.md) for scope and limitations.

## Ubuntu setup

From a fresh checkout or extracted source folder with Python 3.12 and venv support, run the following commands. Skip creation and installation for an already configured environment. CI checks dependency consistency and tests on both platforms. The desktop dashboard screenshots were captured on Windows.

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pip check
.venv/bin/python -m pytest -q
.venv/bin/python -m src
.venv/bin/python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501
```

## Launch the dashboard on Windows

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501
```

Open [the local dashboard](http://127.0.0.1:8501). Start in **Signal Lab** and choose **Run Simulation**. The performance page opens the published evidence without running a live benchmark. See the [user guide](docs/USER_GUIDE.md) and [chart guide](docs/VISUALIZATION_GUIDE.md).

![Default signal analysis with verified decisions and threshold boundaries](docs/screenshots/signal-analysis.png)

## Save and reproduce an experiment

In **Experiment Results**, choose **Prepare downloads** for individual files or a verified ZIP. **Save Locally** keeps the files and ZIP in a separate directory under `results/experiments/`. Select the published or live benchmark explicitly. Exporting never reruns a benchmark.

See the [export guide](docs/EXPORT_GUIDE.md), [verification commands](docs/REPRODUCIBILITY.md) and [complete 10,000-signal example](docs/evidence/simulation/). The example includes the [raw dataset](docs/evidence/simulation/raw_signals.csv), [classified decisions](docs/evidence/simulation/classified_signals.csv) and [selection chart](docs/evidence/simulation/intensity_vs_noise.png).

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

| Signals | Python median (ms) | NumPy median (ms) | Speedup |
| ---: | ---: | ---: | ---: |
| 1,000 | 0.1240 | 0.0022 | 56.36× |
| 10,000 | 2.0986 | 0.0163 | 128.75× |
| 100,000 | 11.7424 | 0.0410 | 286.40× |
| 1,000,000 | 119.0248 | 0.4962 | 239.87× |

The [120 observations](docs/evidence/benchmark_raw.csv) cover classification only on one Windows 11 machine with an Intel Core i7-12650H. Timing depends on hardware, load and software. The million-signal simulation accepted 60,762 with zero disagreements. See the [methodology](docs/BENCHMARK_METHODOLOGY.md).

## Limitations and licensing

Signals are independent synthetic integers without calibration. Scatter plots sample up to 3,000 readings. Unsigned checksums cannot authenticate authorship. No license has been selected. Licensing remains the repository owner's decision.

## Project guide

- [Requirements](docs/PROJECT_REQUIREMENTS.md) define the selection rule and acceptance criteria.
- [Architecture](docs/ARCHITECTURE.md) describes the implemented data flow.
- [Roadmap](docs/ROADMAP.md) lists deliverables by phase.
- [Progress](PROGRESS.md) records verification and next steps.
- [Changelog](CHANGELOG.md) tracks changes toward release.
