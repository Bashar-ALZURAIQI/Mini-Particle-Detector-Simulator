# Phase 05 test report

## Local and isolated runs

| Check | Observed result |
| --- | --- |
| Primary Windows environment at 9ed2461 | pip check clean, 126 passed in 31.98 s |
| Replay regression cases before correction | 8 failed and 7 passed, including five incorrect replay acceptances and three unexpected exception types |
| Temporary CSV removal before correction | The prepared download set remained visible, failing the regression test |
| Final primary suite | 144 passed in 30.70 s |
| Clean Windows clone at 1e31d83 | pip check clean, 144 passed in 27.64 s |

The audit used Python 3.12.5 and the existing pinned requirements. A fresh clone of the confirmed GitHub repository was created under ignored results/ with a separate disposable virtual environment. It was fast-forwarded to the tested commits. No local evidence, packages or environment files were copied from the main checkout. A discovery conflict in the main workspace was corrected by limiting automatic pytest collection to tests/. The final primary suite ran with the disposable clone present.

A separate environment passed installation, pip check, default CLI (621 accepted), custom CLI (130 of 300 accepted with seed 123 and limits 34.5 and 60), baseline loading and a 12-call benchmark over sizes 1,000 and 10,000 with three repetitions and one warm-up. Streamlit started on loopback port 8765 with a healthy response. All six pages returned ready in that installation. The verification server, browser profile, clone, temporary datasets and disposable environment were removed. See [installation instructions](../README.md#clean-installation-on-another-windows-machine).

## Scientific and historical evidence

The generator draws independent discrete uniform intensity and noise samples on 0 through 100 using a seeded local generator. The default rule permits 31 intensity values and 20 noise values. The theoretical acceptance rate is 620/10201, approximately 6.0778355%. The million-reading check reproduced 60,762 accepted and 939,238 rejected (6.0762%, about 0.001636 percentage points below expectation). This is consistent with the sampling model. It cannot establish physical accuracy.

The four original examples returned true, false, false, true. Tests covered the exact 70/19, 70/20 and 69/19 boundaries, fractional thresholds, endpoints, invalid and nonfinite inputs, malformed seeds, the one-signal case, both empty-group cases, mismatched masks and ID ordering.

An independent CSV pass checked every ID, range, measurement, decision and label in both 10,000-row files. It found 621 accepted, 9,379 rejected and zero errors. All ten recorded byte counts and SHA-256 digests matched. No curated data was rewritten.

All 120 historical measurements matched the expected order, repetitions, sizes, thresholds, seed, units and agreement flags. Independent standard-library calculations confirmed the eight summary rows, including extrema, arithmetic mean, median, population SD, inclusive linear quartiles, IQR, throughput, speedup and reduction. The original three benchmark files matched Phase 02. Recomputed median ratios were 56.36×, 128.75×, 286.40× and 239.87× in increasing size order. These refer to the [historical run](BENCHMARK_METHODOLOGY.md), not new timing claims. The injected-clock test confirmed that only classifier calls, including output allocations, occur between timer reads.

## Application and storage

AppTest exercised navigation, empty states, presets, custom settings, pending edits, both filters, source isolation, missing evidence, failed submissions, repeated runs, identity changes, missing downloads and permission failures. Live results stayed separate from published comparisons. Tests also checked per-call agreement, seven figure types, duplicated archive names, malformed metadata, modified CRCs and hashes, failed staging cleanup and duplicate saves.

The clean dashboard ran a million-signal simulation, rendered full-population analysis with at most 100 preview rows and 3,000 scatter points, and saved a complete package. The raw CSV was 12,711,029 bytes, the classified CSV 33,589,545 bytes and the ZIP 10,509,212 bytes. Explicit replay validated every row and both decisions. No peak memory measurement was made.

Chrome verified the default run, sidebar collapse and expansion, individual REPRODUCE.md and ZIP downloads, and reset after refresh. The guide matched the archive member byte for byte. The downloaded simulation passed replay. Page widths matched the checked viewports. Small tables may scroll internally. The dark theme retains white scientific figure backgrounds. These checks do not certify accessibility.

- [Desktop, 1920 × 1080, light](screenshots/qa-desktop.png)
- [Laptop, 1366 × 768, dark](screenshots/qa-laptop.png)
- [Narrow, 390 × 844, dark](screenshots/qa-narrow.png)
- [Full-width statistics, 1366 × 768, light](screenshots/qa-benchmark.png)

## Continuous integration

The [final application-code run at 1e31d83](https://github.com/Bashar-ALZURAIQI/Mini-Particle-Detector-Simulator/actions/runs/49159322847) completed successfully on both windows-latest and ubuntu-latest.

The [documentation run](https://github.com/Bashar-ALZURAIQI/Mini-Particle-Detector-Simulator/actions/runs/49159584952) also passed both jobs. Its Node 20 deprecation annotations prompted an update of checkout and setup-python to their Node 24 versions. The Python version and requirements stayed unchanged.

The [workflow](../.github/workflows/ci.yml) runs on main pushes and pull requests with read-only repository access, Python 3.12, Agg, pip check and pytest. The first [remote run](https://github.com/Bashar-ALZURAIQI/Mini-Particle-Detector-Simulator/actions/runs/49158662164) and the [dashboard correction run](https://github.com/Bashar-ALZURAIQI/Mini-Particle-Detector-Simulator/actions/runs/49159053220) passed. See the [Actions history](https://github.com/Bashar-ALZURAIQI/Mini-Particle-Detector-Simulator/actions/workflows/ci.yml) for later revisions.
