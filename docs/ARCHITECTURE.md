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

## Export and verification

`src/identity.py` assigns a UUID and UTC timestamp at completion. The historical benchmark has a record-derived UUID and an unknown completion time. `src/exporter.py` checks configuration, mask alignment, totals, measurement order and summary consistency. It streams original signals in batches and reuses the benchmark evidence writer.

`src/reproducibility.py` renders standalone figures with Agg under the shared plotting lock. It builds a flat ZIP, checks its contents against the manifest and stages local saves on the destination filesystem before renaming. Its verification command only regenerates simulations when given `--replay`.

`src/downloads.py` connects these functions to Experiment Results. Prepared temporary folders are scoped by session, experiment type, source and ID. Download callbacks read only the chosen file on demand. Local copies survive the session and are excluded from Git. The dashboard has no upload or archive extraction path.

## Responsibilities

Session download entries retain a file-size inventory. The Results page checks availability on reruns and discards incomplete prepared sets. The archive verifier checks bounded member inventories before digest processing. Explicit simulation replay compares configuration, environment settings, summary, ordered headers and full rows against regenerated data. See the [audit](QUALITY_ASSURANCE.md).

Keep computation in src/ independent of the interface so tests can exercise it without starting Streamlit. Use pandas for tabular analysis and Matplotlib for plots. Keep automated checks in tests/.

Use data/ for local datasets, results/ for experiment outputs and results/figures/ for generated plots. These outputs are ignored. Curated documentation images belong in docs/screenshots/. The workflow in .github/workflows/ci.yml runs dependency checks and pytest on Windows and Ubuntu.
