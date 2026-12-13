# Reproducing and verifying experiments

Use PowerShell from the repository root. The reference environment uses Python 3.12.5 and NumPy 2.5.5. Use the existing virtual environment. If dependencies are missing, install the versions pinned by requirements.txt with `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`.

## Published default simulation

```powershell
.\.venv\Scripts\python.exe -m src --count 10000 --seed 42 --min-intensity 70 --max-noise 20
.\.venv\Scripts\python.exe -m pytest tests/test_submission.py::test_curated_simulation -v
```

The [curated simulation](evidence/simulation/) contains 10,000 signals, 621 accepted and 9,379 rejected. The test validates the manifest and regenerates all IDs, intensities, noise values and both masks to check every CSV row. Use the same count as well as seed because the generator draws the entire intensity array before noise. Repeating a simulation creates a new identity. Compare data and decisions independently of timestamps and archive bytes.

## Published benchmark

```powershell
.\.venv\Scripts\python.exe -m src --benchmark --sizes 1000 10000 100000 1000000 --repetitions 15 --warmups 3 --seed 42
.\.venv\Scripts\python.exe -m pytest tests/test_baseline.py tests/test_exporter.py::test_published_exact_records -v
```

The command uses the original integer defaults for intensity (70 inclusive) and noise (20 exclusive). Expect 120 timed observations and exact classification agreement. Hardware, scheduling, cache behavior, power settings and software versions affect timing. Use the [recorded observations](evidence/benchmark_raw.csv) for the original values. The published benchmark has a deterministic ID derived from its records, original source revision 09307df and a null completion time because only its UTC start time was recorded.

## Verify a downloaded or saved package

For trusted local packages, allow up to 128 MiB on disk and in declared uncompressed contents, 11 members and 64 KiB per JSON member. Replay verifies the two CSV headers, every row, configuration copies and the complete simulation summary. Ordinary integrity verification does not regenerate results. See [verification boundaries](QUALITY_ASSURANCE.md#integrity-boundaries).

Replace the example filenames with local paths. Use the Phase 04 code or later.

```powershell
.\.venv\Scripts\python.exe -m src.reproducibility .\benchmark.zip
.\.venv\Scripts\python.exe -m src.reproducibility .\simulation.zip --replay
```

The verifier reads the ZIP without extraction, checks the exact member set, schema and identity, and verifies CRCs, byte sizes and SHA-256 hashes. The manifest excludes itself. A failed check exits with an error. Only explicit simulation replay regenerates data. Comparing saved observations does not invoke the benchmark. Checksums detect corruption but cannot authenticate a package if someone replaces both files and manifest. Use trusted local packages.
