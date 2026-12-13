# Simulation architecture

## Data flow

1. `src/__main__.py` parses CLI arguments into the frozen `ExperimentConfig` in `src/config.py`.
2. `src/generator.py` creates a local NumPy `default_rng(seed)`. It draws all intensities first and all noise values second, independently and uniformly from integers 0 through 100 inclusive. Both arrays use uint8. Sequential int32 IDs start at 1. Changing count changes where the noise draws begin.
3. `src/simulator.py` calls `src/validation.py` once before classification to check thresholds and aligned, nonempty, one-dimensional real arrays with finite values in range.
4. Both kernels in `src/algorithms.py` assume validated inputs. The loop fills a Boolean array one element at a time. NumPy combines comparisons in the first comparison's output buffer. Neither writes to the measurements.
5. Validation checks both Boolean shapes against the requested count and compares every decision with `np.array_equal`. Disagreement raises an error identifying the first differing ID. Only verified masks reach the summary.

## Benchmark data flow

The CLI selects either simulation or benchmarking. `src/environment.py` collects allowlisted metadata before timing. `src/benchmark.py` reuses the generator, validators and kernels directly. It returns verified measurement records in execution order. `src/statistics.py` groups paired records and calculates descriptive statistics and median comparisons.

The CLI prints the comparisons. With `--save-evidence`, `src/evidence.py` writes two CSV files and one environment JSON file after measurement. Local outputs stay ignored. The reviewed baseline lives in docs/evidence/. Future interfaces can consume the records without parsing CLI text.

## Dashboard

`app.py` registers six native Streamlit pages in `app_pages/`. Shared presentation in `src/dashboard.py` renders metric cards, tables and settings. Successful submissions replace separate simulation and live benchmark entries in session state. Changing draft controls does not run the kernels. The CLI and dashboard share the same computational functions.

`run_simulation` checks ordered IDs and lengths and returns the original Signals alongside both masks. The optional final field preserves older positional construction. `src/analysis.py` computes full statistics and limits previews to 100 readings. Only the scatter uses seeded sampling, capped at 3,000 points. The preview filter reruns independently.

`src/baseline.py` reads all three published files, checks the raw schedule and recomputes comparisons against the saved summary. A live run captures its own metadata and measurements without writing evidence. `src/visualization.py` builds standalone Matplotlib figures. The UI serializes rendering under a lock and clears figures after producing in-memory PNGs.

## Responsibilities

Keep computation in src/ independent of the interface so tests can exercise it without starting Streamlit. Use pandas for tabular analysis and Matplotlib for plots. Keep automated checks in tests/.

Use data/ for local datasets, results/ for experiment outputs and results/figures/ for generated plots. These outputs are ignored. Curated documentation images belong in docs/screenshots/. The .github/workflows/ directory is reserved for later automation.
