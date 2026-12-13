# Saving experiments

Open **Experiment Results** in the [dashboard](USER_GUIDE.md). Check the run ID, configuration and source before saving. A simulation uses the latest successful Signal Lab submission. For benchmark data choose the published baseline or the latest successful live run. Changing controls alone does not change a completed result.

![Experiment Results after saving the default 10,000-signal simulation](screenshots/experiment-export.png)

## Choose a destination

- **Prepare downloads** creates a temporary, verified package. Download the complete ZIP or select a single file and use **Download selected file**. The browser chooses its download destination. The ZIP filename contains the experiment type and ID.
- **Save Locally** works with or without prior preparation. It saves the individual files plus `experiment.zip` under `results/experiments/<type>-<id>/` on the machine running Streamlit. A repeated save leaves the previous directory untouched. A newly completed run gets another ID even when the settings match.
- Temporary preparation is separate from preservation. Session state can disappear after a reload or server restart. Keep the ZIP or local folder to retain the experiment. The dashboard does not import saved runs.

## Package schema 1.0

Each ZIP contains UTF-8 CSV, JSON and Markdown files plus 240 dpi PNGs. Members have flat relative names. The common files are:

| File | Purpose |
| --- | --- |
| experiment_config.json | Run ID, type, source, UTC completion when known, schema version, Git revision when available and settings |
| environment.json | Clock context, operating system, CPU, logical CPUs, RAM when available, Python and package versions, timer and configuration |
| REPRODUCE.md | Experiment-specific commands and expected checks |
| manifest.json | Identity and byte lengths and SHA-256 digests of all other members |

### Simulation

`raw_signals.csv` contains signal_id, intensity and noise in original ID order. `classified_signals.csv` retains these columns and adds python_accepted, numpy_accepted and decision. The Boolean columns use True and False. The final column uses Accepted and Rejected. `simulation_summary.json` reports settings, counts, percentages and exact mask equivalence.

The four figures cover decision counts, intensity, noise and joint selection. Only the scatter is sampled, deterministically at up to 3,000 readings. Both CSV files retain every row.

### Benchmark

`benchmark_raw.csv` retains every verified observation, including size, algorithm, one-based repetition and execution position, nanoseconds, milliseconds, seed and thresholds. `benchmark_summary.csv` has one row per method and size with count, time statistics in milliseconds, throughput in signals per second, speedup, reduction percentage and agreement. See [methodology](BENCHMARK_METHODOLOGY.md) for formulas. The figures cover median time, speedup and timing variability.

## Storage and troubleshooting

CSV generation uses batches of 8,192 rows. A million readings can produce tens of MB of CSV data. Allow enough disk space for temporary files, the ZIP and a second staged copy when saving. Streamlit loads the requested download into memory on click. Prefer local saving for large files or constrained browsers. If saving fails, check disk space and write permissions before retrying. An interrupted process may leave temporary folders. Only use a completed package after [verification](REPRODUCIBILITY.md).
