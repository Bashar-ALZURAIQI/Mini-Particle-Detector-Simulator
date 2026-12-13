# Developer study guide

Use this as a code reading exercise. Run the small example first, predict what the masks should contain and explain each check in your own words. The [expanded report](TECHNICAL_REPORT.md) gives the measurements and formulas.

## 1. Follow a request

[The package](../src/__init__.py) is the starting point for imports. Running `python -m src` with the project interpreter executes [__main__.py](../src/__main__.py). Its main function parses options, constructs a configuration and prints the simulation summary or calls benchmark_report. [app.py](../app.py) is a second entry point. It registers six pages and reads completed runs to display sidebar badges. The CLI and pages call the same computational modules.

[config.py](../src/config.py) defines the frozen ExperimentConfig. It holds a count from 1 to 1,000,000, a nonnegative integer seed and two finite cutoffs in [0, 100]. validate_thresholds also protects direct array calls through validation. Fractional thresholds are useful even for integer readings. A minimum of 70.5 first admits 71. Freezing a configuration prevents accidentally changing the recorded settings after a run.

## 2. Generate and validate

[generator.py](../src/generator.py) maps an ExperimentConfig to Signals. Its three arrays share the same index. IDs start at 1 and use int32. The two measurements use uint8 because 0 through 100 fits in one byte. The upper bound to integers is exclusive.

```python
rng = np.random.default_rng(config.seed)
intensity = rng.integers(0, 101, config.count, dtype=np.uint8)
noise = rng.integers(0, 101, config.count, dtype=np.uint8)
```

The generator draws the entire intensity column first. Changing count changes which random numbers supply noise. Preserve count, seed, dtype, call order and NumPy version to replay the data. The thresholds affect only the decisions.

[validation.py](../src/validation.py) checks real numeric arrays with one dimension, equal nonzero lengths and finite values in range. NaN fails the ordinary min/max comparisons. [simulator.py](../src/simulator.py) also checks that IDs begin at 1, step by 1 and align with the requested count.

## 3. Trace the classifiers

Try this in the project interpreter from the repository root.

```python
import numpy as np
from src.algorithms import classify_loop, classify_vectorized
from src.validation import validate_inputs, verify_equivalence

i = np.array([69, 70, 70, 100], dtype=np.uint8)
n = np.array([0, 19, 20, 0], dtype=np.uint8)
validate_inputs(i, n, 70, 20)
a = classify_loop(i, n)
b = classify_vectorized(i, n)
assert verify_equivalence(a, b, 4)
assert a.tolist() == [False, True, False, True]
```

In [algorithms.py](../src/algorithms.py), classify_loop allocates a Boolean array and writes one output per index. Python's scalar `and` skips the second test when the first fails. classify_vectorized uses two array operations.

```python
mask = intensity >= min_intensity
mask &= noise < max_noise
```

The first comparison creates a new output. The second updates it with an elementwise AND, leaving the input arrays intact. Using scalar `and` on those arrays would require a single truth value for many elements. Both methods do O(n) work and return n Boolean values. The loop has constant extra working storage. Vectorization trades a temporary comparison array for less interpreter overhead.

verify_equivalence requires two Boolean arrays of shape (count,) and uses np.array_equal. A disagreement reports the first failing ID. run_simulation returns a SimulationResult with signals, masks, agreement, accepted count, settings, identity and environment. np.count_nonzero counts true values. Rejected equals total minus accepted. Each percentage divides its count by total and multiplies by 100.

## 4. Separate timing from correctness

[benchmark.py](../src/benchmark.py) converts BenchmarkConfig into an experiment per size. run_benchmark returns a list of Measurement objects. Trace _run_size to see input validation, a reference loop mask, the initial vectorized check and warm-ups. The timed section in _measure is short.

```python
start = time.perf_counter_ns()
mask = classifier(*inputs)
stop = time.perf_counter_ns()
```

Both outputs in a pair are checked after timing. The record preserves size, method, repetition, order, elapsed time, parameters and agreement. Warm-ups exercise each path without entering the statistics. Order alternates to distribute first-position effects. Fifteen pairs leave one extra Python-first pair at each size. Generation and rendering could dominate short calls if placed inside the timer.

[statistics.py](../src/statistics.py) turns nanosecond samples into TimingStats via timing_stats. summarize groups measurements into Comparison objects. Sort 15 samples and read the eighth for the median. The mean uses all values. Population SD divides the squared deviation sum by 15 before taking its square root. Linear quartiles give IQR = Q3 − Q1. For one million rows, 119.0248 / 0.4962 ≈ 239.87. The time reduction is 100 × (1 − 0.4962 / 119.0248) ≈ 99.58%. Divide size by median seconds for throughput.

[evidence.py](../src/evidence.py) writes local raw measurements, comparisons and environment when explicitly requested. [baseline.py](../src/baseline.py) reads the curated files into BenchmarkRun, checks the schedule and compares derived summaries. load_baseline returns 120 existing measurements without timing a call. Keep these separate from a new live experiment.

## 5. Follow the dashboard state

In [app_pages](../app_pages/), overview.py introduces the workflow and about.py explains assumptions. lab.py stores the completed SimulationResult under `st.session_state.simulation` only on a successful run. Editing a setting can trigger a rerun. It leaves the last completed experiment intact. analysis.py reads that result and updates the preview filter in a fragment. benchmark.py separates a submitted live run under `live` from the published source. results.py selects completed objects for export. [dashboard.py](../src/dashboard.py) shares settings, summaries, comparison tables and chart rendering. Download before ending the session.

[analysis.py](../src/analysis.py) returns pandas tables from describe and preview. The first uses every row for group statistics. Empty groups have no defined mean. The second limits the view to 100 matching rows. sample_indices uses the seed to select up to 3,000 indices without replacement. [visualization.py](../src/visualization.py) returns Matplotlib figures. Trace distribution, histogram for each field, scatter, medians, speedup and variability. Only scatter samples data. Rendering uses a plotting lock and closes figures to avoid accumulating state.

## 6. Preserve a completed run

- [identity.py](../src/identity.py) attaches Identity at completion. Live runs get UUID4, UTC time and revision when available. The published benchmark uses UUID5 derived from records. Only its start time was recorded, so its completion time remains empty.
- [environment.py](../src/environment.py) captures machine, software and configuration information. [exporter.py](../src/exporter.py) writes CSV and JSON via write_data and write_json. Simulation rows are processed in batches of 8,192 to limit intermediate storage.
- [downloads.py](../src/downloads.py) supplies export_controls. It associates prepared files with the run, checks availability on reruns and offers individual files, a ZIP and local saving.
- [reproducibility.py](../src/reproducibility.py) builds instructions, prepares a flat archive, verifies it and supports save_locally. verify_archive checks the member list, CRCs, lengths, SHA-256 digests and identity without extraction. The manifest omits itself. A changed payload and rewritten manifest can agree, so use a trusted source.
- For a simulation, pass replay=True to regenerate and compare headers, settings, every row and summary. See [commands](REPRODUCIBILITY.md). An experiment ZIP and the submission ZIP serve different purposes. Only an experiment ZIP follows this verifier's schema.

## 7. Defend a result with a test

Run ` .\.venv\Scripts\python.exe -m pytest -q ` in PowerShell. Read [generation tests](../tests/test_generation.py) and [algorithm tests](../tests/test_algorithms.py) for input and boundary expectations. [Timing tests](../tests/test_benchmark.py) check the schedule without requiring a particular speedup. [Submission tests](../tests/test_submission.py) check the curated example. [Archive regressions](../tests/test_archive_audit.py) distinguish changed bytes from incorrect content with updated hashes. [Dashboard regressions](../tests/test_dashboard_audit.py) cover missing prepared files.

[GitHub Actions](../.github/workflows/ci.yml) checks pushes to main and pull requests on Ubuntu and Windows with Python 3.12. It installs pinned dependencies, runs pip check and invokes pytest with a noninteractive Matplotlib backend. Green jobs demonstrate the tested behavior on those runners. They cannot reproduce a historical machine's exact timings.
