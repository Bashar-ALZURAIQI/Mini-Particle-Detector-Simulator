# Dashboard user guide

From the repository root, use PowerShell and the existing environment.

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501
```

Open [the local dashboard](http://127.0.0.1:8501). Use the sidebar to switch pages. Collapse it for more space or reopen it with the upper-left control. Streamlit settings offer light and dark themes. Stop the process with Ctrl+C.

## Start a simulation

1. **Overview** shows whether a simulation exists. Until you run a live benchmark, it displays the dated published comparison.
2. In **Signal Lab**, select a preset or enter 1 to 1,000,000 signals. Choose a non-negative integer seed and two thresholds from 0 to 100. The lower intensity bound is inclusive and the upper noise bound is exclusive.
3. Select **Run Simulation**. With 10,000 signals, seed 42 and thresholds 70 and 20, expect 621 accepted and 9,379 rejected with the pinned environment. Changing the controls leaves completed results intact until a new run succeeds.
4. Open **Signal Analysis**. Compare the full dataset with the accepted and rejected groups. The preview shows the first 100 matching IDs at most. Changing its filter affects only the preview.

![Signal Analysis with the verified default run and 3,000 sampled points](screenshots/signal-analysis.png)

## Compare classifiers

In **Performance Benchmark**, choose the published December 13, 2026 run to inspect the evidence without executing a benchmark. The source includes all 120 raw measurements. If any evidence file is missing or inconsistent, check the three files in docs/evidence/ against Git.

Choose **Live benchmark — current session** to run locally. Remove unwanted counts and type a custom count followed by Enter. Choose up to six distinct sizes, 1–30 repetitions and 0–10 warm-ups per method per size. For a quick run try 1,000 and 10,000 with three repetitions and one warm-up. Set the seed and thresholds, then select **Run Benchmark**. Larger runs take longer. Avoid competing workloads when comparing timings.

![Published benchmark showing median times and speedup](screenshots/benchmark.png)

**Experiment Results** separates the last successful simulation, the latest live benchmark and the published evidence. Expand each benchmark's metadata for hardware, software and settings. The two experiments have independent controls. Match their settings deliberately when comparing them.

**About & Methodology** explains the algorithms, formulas and CLI commands. See the [chart guide](VISUALIZATION_GUIDE.md) and [benchmark protocol](BENCHMARK_METHODOLOGY.md) for detail.

## Session limits

Use the sidebar collapse button for wider charts and the chart fullscreen control to inspect small labels. The benchmark statistics table spans the main column. On narrow screens scroll inside wide tables to see the remaining columns. If temporary files expire, return to Experiment Results and prepare downloads again.

Navigation preserves completed results in the same connected tab. Refreshing the browser or restarting the server may reset the session. A successful run replaces the previous result of that type.

Before leaving, open **Experiment Results**. Check the experiment ID and choose **Prepare downloads** for a ZIP or individual files. **Save Locally** preserves a separate folder under `results/experiments/` on the server. The benchmark selector switches between the published and live sources. Neither option changes the published evidence. See the [export guide](EXPORT_GUIDE.md) and [verification instructions](REPRODUCIBILITY.md).
