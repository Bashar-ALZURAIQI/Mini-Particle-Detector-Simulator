# Planned architecture

## Data flow

1. The Streamlit interface collects the sample count, seed and thresholds.
2. A generator produces aligned intensity and noise arrays from the seed.
3. A Python loop and a vectorized NumPy implementation consume the same arrays and thresholds independently.
4. An equivalence check compares mask shape, Boolean type and every decision. A mismatch stops performance reporting.
5. The benchmark runner times classification separately from generation, comparison, plotting and export. It retains individual measurements for statistical summaries.
6. Charts and exports use the same experiment settings, decisions and measurements.

## Responsibilities

Keep computation in src/ independent of the interface so tests can exercise it without starting Streamlit. Use pandas for tabular analysis and Matplotlib for plots. Keep automated checks in tests/.

Use data/ for local datasets, results/ for experiment outputs and results/figures/ for generated plots. These outputs are ignored. Curated documentation images belong in docs/screenshots/. The .github/workflows/ directory is reserved for later automation.
