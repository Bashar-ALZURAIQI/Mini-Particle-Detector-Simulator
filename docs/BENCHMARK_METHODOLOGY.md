# Classification benchmark

How much elapsed time do the two Phase 01 classifiers need to produce identical decisions on the same synthetic readings? The unit of work is one full array classification, including output allocation.

## Reproduction

Use the project root in PowerShell with the pinned environment. The measured implementation is commit `09307df`.

```powershell
.\.venv\Scripts\python.exe -m pytest -v
.\.venv\Scripts\python.exe -m src --benchmark --save-evidence
```

The second command replaces three files under results/. Omit `--save-evidence` for a console-only run. The checked-in [raw records](evidence/benchmark_raw.csv), [summary](evidence/benchmark_summary.csv) and [environment](evidence/environment.json) preserve the original run.

## Protocol

1. For each of 1,000, 10,000, 100,000 and 1,000,000 signals, restart NumPy's default generator at seed 42. Draw one dataset of independent uniform uint8 intensity and noise values from 0 through 100. Validate once. Both methods receive the same arrays and use intensity >= 70 and noise < 20.
2. Run both classifiers once and compare Boolean type, shape and every element. Keep the loop mask as the reference. Run three additional untimed warm-up pairs per size to exercise the code and memory before measurement.
3. Measure 15 pairs per size. Python starts odd repetitions and NumPy starts even ones. This gives Python eight first positions and NumPy seven. The raw order column is the one-based position within a pair.
4. Read `time.perf_counter_ns()` immediately before and after each classifier call. Include normal Boolean output and temporary allocations. Exclude generation, validation, comparisons, summaries, output and file access. After both calls compare each mask against the reference. Abort on disagreement or invalid duration.
5. Retain all 120 timed observations, including extremes. The initial checks and 24 warm-up calls contribute no timing rows.

The Python loop indexes NumPy scalar elements and short-circuits its condition. The vectorized version performs two array comparisons and combines them in the first output buffer. Both have O(n) time complexity. The number of readings determines how work grows, while interpreter overhead and the cost of array operations affect elapsed time. This comparison applies to these two implementations only.

## Statistics

Raw durations use nanoseconds. Divide by 1,000,000 for milliseconds. Each group of 15 contributes a minimum, maximum, arithmetic mean, median, population standard deviation (divide squared deviations by 15, ddof=0) and interquartile range (75th minus 25th percentile, linear interpolation at index (n - 1) times the quantile). The population here is the recorded series.

Use the median to reduce the influence of extreme durations. With P and V denoting Python and NumPy median milliseconds, speedup is P/V and time reduction is 100 times (1 - V/P). Values below 1x imply negative reduction. Both summary rows for a size repeat these paired statistics. Throughput is 1,000 times signal count divided by the corresponding median milliseconds.

## Measured results

Run started 2026-12-13 at 19:44:10 UTC on Windows 11 build 10.0.26300, Intel Core i7-12650H, 16 logical CPUs, 16 GiB installed RAM, Python 3.12.5 and NumPy 2.5.5. Windows QueryPerformanceCounter reported 100 ns resolution. All measured masks matched exactly.

| Signals | Python median (ms) | NumPy median (ms) | Speedup | Time reduction |
| ---: | ---: | ---: | ---: | ---: |
| 1,000 | 0.1240 | 0.0022 | 56.36x | 98.2258% |
| 10,000 | 2.0986 | 0.0163 | 128.75x | 99.2233% |
| 100,000 | 11.7424 | 0.0410 | 286.40x | 99.6508% |
| 1,000,000 | 119.0248 | 0.4962 | 239.87x | 99.5831% |

## Interpretation and limitations

The largest observed speedup occurred at 100,000 signals. At 10,000 signals NumPy times ranged from 0.0034 to 0.0624 ms, so a single reading would give an unstable comparison. The smallest NumPy median spans only 22 timer resolution intervals. Clock reads and call overhead matter for such short calls.

The run reused one dataset per size on one machine. Cache state, background activity, scheduling, power management and software versions can change timings. Alternating order reduces one source of bias but cannot isolate these effects. Reproduction should yield identical classifications with the pinned inputs and software. Timing variation is expected. Agreement establishes consistency between implementations and says nothing about real detector accuracy.
