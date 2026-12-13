# Progress

## PHASE 00 - Complete

- Verified Python 3.12.5 in the existing Windows virtual environment. NumPy, pandas, Matplotlib, Streamlit and pytest imported successfully. pip check found no broken requirements.
- Preserved requirements.txt and created the package, test, data, output, documentation and workflow directories.
- Checked ignore rules and verified that no virtual environment files were staged or tracked.
- Configured the confirmed GitHub origin and published the initial scaffold on main in commit 679337f.
- Recorded requirements, planned architecture and the seven-phase roadmap.

## PHASE 01 - Complete

The simulation core and CLI passed 56 pytest cases. The original four signals produced [True, False, False, True] in both implementations. A deliberately reordered mask with equal counts triggered a verification error.

Observed CLI results with NumPy 2.5.5, seed 42, intensity >= 70 and noise < 20 follow. Each row used a fresh generator.

| Signals | Accepted | Rejected | Acceptance | Rejection | Exact mask match |
| ---: | ---: | ---: | ---: | ---: | --- |
| 10 | 0 | 10 | 0.0000% | 100.0000% | Yes |
| 1,000 | 54 | 946 | 5.4000% | 94.6000% | Yes |
| 10,000 | 621 | 9,379 | 6.2100% | 93.7900% | Yes |
| 100,000 | 5,926 | 94,074 | 5.9260% | 94.0740% | Yes |
| 1,000,000 | 60,762 | 939,238 | 6.0762% | 93.9238% | Yes |

## PHASE 02 - Complete

All 93 tests passed, including the original 56. All 120 measured masks matched the verified reference. Independent recalculation from raw nanoseconds confirmed eight summary rows.

| Signals | Python median (ms) | NumPy median (ms) | Speedup |
| ---: | ---: | ---: | ---: |
| 1,000 | 0.1240 | 0.0022 | 56.36x |
| 10,000 | 2.0986 | 0.0163 | 128.75x |
| 100,000 | 11.7424 | 0.0410 | 286.40x |
| 1,000,000 | 119.0248 | 0.4962 | 239.87x |

See the [protocol and evidence](docs/BENCHMARK_METHODOLOGY.md) for interpretation and limitations.

## PHASE 03 - Complete

The six-page Streamlit dashboard provides seven Matplotlib charts and keeps simulation, live timing and published data separate. All 109 tests passed, including the original 93. A million-signal run used a 100-row preview and 3,000-point scatter. The running app completed a live comparison with 12 timed observations and reproduced the custom 300-signal case with 130 accepted. All six sections loaded and two browser screenshots are in the [user guide](docs/USER_GUIDE.md).

## PHASE 04 - Complete

All 126 tests passed. The [default submission](docs/evidence/simulation/) matched regenerated values and both masks for all 10,000 IDs. The custom 300-reading replay accepted 130. The million-signal test verified both complete CSV row counts and the package checksums. Chrome downloaded the simulation and published benchmark archives and an individual guide. Local saves retained the simulation and a separate 12-observation live benchmark. The original 120 published observations remain unchanged.

## PHASE 05 - Complete

The 126-test baseline and 144-test expanded suite passed. The audit reproduced the historical summary rows and the default dataset, exercised a million-row export and replay, and verified the clean Windows installation. See the [test report](docs/TEST_REPORT.md) and [acceptance checklist](docs/ACCEPTANCE_CHECKLIST.md).

## PHASE 06 - Delivery materials prepared

Engineering work is complete. The existing Windows environment passed pip check and 144 tests in 36.79 seconds. Streamlit AppTest opened all six sections. Verification reproduced 621 accepted signals at 10,000 and 60,762 at one million with zero disagreements. All ten simulation payload hashes matched. The original 120 timing observations remain unchanged.

Word and PowerPoint opened the editable files. The rendered PDFs were inspected across two A4 pages and eight widescreen slides. The [submission guide](delivery/SUBMISSION_README.md) separates deliverables from supplementary study materials. The demonstration has 339 spoken words.

Release preparation is complete. The developer still needs to record the demonstration and review the materials. The v1.0.0 tag and GitHub Release await explicit approval. Licensing remains an owner decision.
