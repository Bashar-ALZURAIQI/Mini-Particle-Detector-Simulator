# Simulation architecture

## Data flow

1. `src/__main__.py` parses CLI arguments into the frozen `ExperimentConfig` in `src/config.py`.
2. `src/generator.py` creates a local NumPy `default_rng(seed)`. It draws all intensities first and all noise values second, independently and uniformly from integers 0 through 100 inclusive. Both arrays use uint8. Sequential int32 IDs start at 1. Changing count changes where the noise draws begin.
3. `src/simulator.py` calls `src/validation.py` once before classification to check thresholds and aligned, nonempty, one-dimensional real arrays with finite values in range.
4. Both kernels in `src/algorithms.py` assume validated inputs. The loop fills a Boolean array one element at a time. NumPy combines comparisons in the first comparison's output buffer. Neither writes to the measurements.
5. Validation checks both Boolean shapes against the requested count and compares every decision with `np.array_equal`. Disagreement raises an error identifying the first differing ID. Only verified masks reach the summary.

## Planned extensions

Future benchmarks will isolate the kernels from validation, generation and reporting. The dashboard and exports will consume results independently of the CLI.

## Responsibilities

Keep computation in src/ independent of the interface so tests can exercise it without starting Streamlit. Use pandas for tabular analysis and Matplotlib for plots. Keep automated checks in tests/.

Use data/ for local datasets, results/ for experiment outputs and results/figures/ for generated plots. These outputs are ignored. Curated documentation images belong in docs/screenshots/. The .github/workflows/ directory is reserved for later automation.
