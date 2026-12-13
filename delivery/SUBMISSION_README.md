# Submission guide

**Mini Particle Detector Simulator** · Bashar Alzuriqi · Supervisor Aasim · Engineering Career Launch Program (ECLP)

## Review materials

1. Read the [two-page report](Mini_Particle_Detector_Technical_Report.pdf) or edit the [Word source](Mini_Particle_Detector_Technical_Report.docx).
2. Present the [eight slides](Mini_Particle_Detector_Presentation.pptx) or use the [PDF copy](Mini_Particle_Detector_Presentation.pdf).
3. Rehearse the [demonstration](DEMONSTRATION_SCRIPT.md). The 339 spoken words allow roughly three minutes with navigation. The developer still needs to record the video.

## Run the submitted source

Extract the full submission ZIP. Open a terminal in the folder containing app.py and requirements.txt. Use Python 3.12 with the [Windows or Ubuntu setup instructions](../README.md). Skip cloning when working from the ZIP. After installing the pinned requirements in that environment, run these commands in PowerShell.

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m src
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1
```

Expect 621 of 10,000 signals accepted and exact agreement. Use Signal Lab to run the same settings. Performance Benchmark opens recorded data. See [replay instructions](../docs/REPRODUCIBILITY.md) for individual experiment ZIPs. The full submission ZIP contains source and documents and has its own external SHA-256 digest.

## Evidence and supplementary reading

The [curated simulation](../docs/evidence/simulation/) includes raw and classified rows, figures, settings and a manifest. The [raw timings](../docs/evidence/benchmark_raw.csv), [summary](../docs/evidence/benchmark_summary.csv) and [environment](../docs/evidence/environment.json) support the results table.

The [expanded report](../docs/TECHNICAL_REPORT.md), [slide outline](../docs/PRESENTATION_OUTLINE.md), [study guide](../docs/DEVELOPER_STUDY_GUIDE.md) and [defense questions](../docs/DEFENSE_QA.md) are supplementary. The project is prepared for v1.0.0 review. Publication requires owner approval.
