# Mini Particle Detector Simulator

An educational project for comparing how a Python loop and NumPy select signals from synthetic detector readings. The planned dashboard will show which readings pass a configurable rule and how long each implementation takes.

This project does not model real particle physics and has no official CERN affiliation.

- **Developer** Bashar Alzuriqi
- **Supervisor** Aasim
- **Program** Engineering Career Launch Program (ECLP)
- **Target release** v1.0.0

## Current state

Phase 00 provides the repository structure and project plan. The simulator and dashboard are not implemented yet.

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
