# Mini Particle Detector Simulator v1.0.0

Prepared for review. The tag and GitHub Release await explicit approval.

Bashar Alzuriqi · Supervisor Aasim · Engineering Career Launch Program (ECLP)

## What the project includes

- Generate 1 to 1,000,000 seeded synthetic readings and compare independent sequential Python and vectorized NumPy classifiers. The default rule accepts intensity ≥ 70 and noise < 20.
- Inspect six Streamlit sections and seven scientific charts. Explore thresholds, view full counts, examine a repeatable scatter sample and compare published and live performance.
- Export complete simulation or benchmark packages with CSV, JSON, PNG, reproduction instructions and SHA-256 manifests. Verify archive contents and replay simulations from their settings.
- Read the [two-page report](../delivery/Mini_Particle_Detector_Technical_Report.pdf) and [presentation](../delivery/Mini_Particle_Detector_Presentation.pptx). See the [submission guide](../delivery/SUBMISSION_README.md) for editable sources and the demonstration script.

## Verification

The default run accepted 621 of 10,000 signals. The million-row run accepted 60,762. Both classifiers agreed on every row in both runs. All 144 automated tests passed locally. [Windows and Ubuntu CI](https://github.com/Bashar-ALZURAIQI/Mini-Particle-Detector-Simulator/actions/runs/49159827217) passed on the verified engineering baseline.

The [benchmark](BENCHMARK_METHODOLOGY.md) retained all 120 classification measurements across four sizes with three warm-ups and 15 timed calls per method per size. Call order alternated on identical validated inputs. At one million signals the recorded Python and NumPy medians were 119.0248 ms and 0.4962 ms (239.87×).

## Installation and limitations

Extract the submitted source or clone the repository. Create a Python 3.12 virtual environment for a fresh installation, activate it and run `python -m pip install -r requirements.txt`, `python -m pip check`, then `python -m streamlit run app.py`. See the [README](../README.md) for platform commands and tests.

Signals have no physical calibration or CERN affiliation. Timing ratios depend on hardware and load. An unsigned manifest cannot authenticate authorship. Session data can disappear on refresh. See the [audit](QUALITY_ASSURANCE.md). Licensing remains an owner decision.

## Proposed release assets

Attach the verified source submission ZIP with its SHA-256 digest and the PDF and editable report and presentation files. Include the [script](../delivery/DEMONSTRATION_SCRIPT.md). The developer's video is pending.
