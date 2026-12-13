# How much time does vectorization save for a fixed selection rule?

Bashar Alzuriqi · Supervisor Aasim · Engineering Career Launch Program (ECLP)

[Two-page report](../delivery/Mini_Particle_Detector_Technical_Report.pdf) · [Editable report](../delivery/Mini_Particle_Detector_Technical_Report.docx)

## Experiment and architecture

The question is whether replacing a Python loop with NumPy array operations changes any decision and how the median cost of one classification changes with input size. Correctness is a prerequisite for timing. The unit of observation for performance is one call over a complete pair of arrays. A million signals in one call still produce just one elapsed time.

The CLI and six Streamlit pages share the same [core](../src/). Configuration and validation guard the inputs. The generator creates aligned arrays. The simulator calls independent kernels, checks both masks and derives totals. The benchmark calls those kernels directly to isolate classification. Statistics summarize the recorded durations. The baseline loader checks historical records separately from live runs. Analysis and visualization consume completed results. Identity, environment, export and replay modules preserve the settings, data and provenance. See the [module walkthrough](DEVELOPER_STUDY_GUIDE.md).

## Sampling and predictions

The generator starts a local NumPy default_rng with seed 42 and creates int32 IDs from 1 to n. It draws n intensities followed by n noise values as independent discrete uniform uint8 samples on {0,…,100}. The upper bound passed to integers is 101. Changing n shifts the start of the noise draws. A fixed seed alone therefore cannot reconstruct a run of unknown size.

The indicator for row i is 1 exactly when Iᵢ ≥ 70 and Nᵢ < 20. The model assigns equal probability to 101² pairs. Of these, 31 × 20 pass. Thus p = 620/10201 ≈ 6.0778355%. For independent rows the expected count is np and the standard deviation of the count is √(np(1−p)). At 10,000 rows the expectation is about 608 with a standard deviation of about 24. The difference between 621 and the expectation is plausible under the model. Agreement with an expected count cannot establish that the right rows passed.

| Rows | Accepted | Rejected | Fraction accepted | Disagreements |
| ---: | ---: | ---: | ---: | ---: |
| 10,000 | 621 | 9,379 | 6.21% | 0 |
| 1,000,000 | 60,762 | 939,238 | 6.0762% | 0 |

The [curated example](evidence/simulation/) contains the smaller run. Recheck the larger run with the project interpreter and `-m src --count 1000000`. Its rows are excluded from delivery.

## Algorithms and cost

The loop allocates a Boolean output, indexes a NumPy scalar for each row and skips the noise comparison when intensity fails. The vectorized method compares the intensity array, then combines the noise comparison into that mask in place. Both traverse a number of elements proportional to n. Both require O(n) time and O(n) output. The loop needs constant additional working space. NumPy uses an additional O(n) temporary comparison. Compiled array loops reduce per-element interpreter work even though they evaluate both conditions. No hardware counter measured the contribution of any specific instruction or cache effect.

## Timing and statistical method

On Windows 11, an Intel Core i7-12650H with 16 logical CPUs and 16 GiB RAM ran Python 3.12.5 and NumPy 2.5.5. See the [environment](evidence/environment.json). Each size starts from the same seed. Both methods receive the same validated inputs. An equivalence check precedes three untimed warm-ups per method. Each of 15 pairs alternates which method starts, giving Python eight first positions and NumPy seven. All 4 × 15 × 2 durations remain in the [raw CSV](evidence/benchmark_raw.csv).

Two perf_counter_ns readings bracket one classifier call including output allocation. Generation, validation, comparisons against the reference, summary calculations, display and export fall outside. The experiment measures elapsed time, including scheduling delays. Nanosecond units do not guarantee nanosecond resolution.

For k = 15 durations tᵢ in milliseconds (nanoseconds divided by 10⁶), the mean is Σtᵢ/k. The median is the eighth sorted value. Population SD = √(Σ(tᵢ−mean)²/k). For quantile q, linearly interpolate at zero-based rank (k−1)q. IQR = Q₀.₇₅ − Q₀.₂₅. If P and V denote the respective medians, speedup = P/V, reduction = 100(1−V/P)% and throughput = 1000n/median_ms signals per second. The ratio uses separate medians, so it need not equal the median of paired ratios.

| Signals | Python median (ms) | NumPy median (ms) | Speedup |
| ---: | ---: | ---: | ---: |
| 1,000 | 0.1240 | 0.0022 | 56.36× |
| 10,000 | 2.0986 | 0.0163 | 128.75× |
| 100,000 | 11.7424 | 0.0410 | 286.40× |
| 1,000,000 | 119.0248 | 0.4962 | 239.87× |

The [eight summaries](evidence/benchmark_summary.csv) show substantial variation at 10,000 signals. NumPy took 0.0034–0.0624 ms with a mean of 0.02317 ms and median of 0.0163 ms. Reporting the median reduces sensitivity to extreme observations while retaining every observation in the distribution. The speedup peaked at 100,000 and declined at one million. These observations do not isolate the cause.

## Visual interpretation

The scatter plot samples up to 3,000 rows without replacement using the simulation seed. Duplicate coordinates can overlap. Use full decision counts for frequency and two full integer histograms for the marginal distributions. On the performance page, logarithmic median times expose both scales, the speedup plot marks parity at 1× and box plots display dispersion with 1.5 IQR whiskers and separate extreme points. See the [seven chart descriptions](VISUALIZATION_GUIDE.md).

## Verification and limitations

A completed experiment carries an identity, settings and environment. CSV preserves rows, JSON preserves structured metadata and summaries, and PNG records figures. The manifest lists payload sizes and SHA-256 digests. The verifier checks the flat ZIP inventory, CRCs, bytes and identity. [Simulation replay](REPRODUCIBILITY.md) regenerates inputs and checks ordered headers, rows, labels, both masks and summary values. Matching unsigned hashes cannot authenticate the author. A benchmark can be reanalyzed from archived measurements. A fresh run produces new observations.

All 144 tests passed locally. The [baseline workflow](https://github.com/Bashar-ALZURAIQI/Mini-Particle-Detector-Simulator/actions/runs/49159827217) passed on Windows and Ubuntu. Tests include boundary cases, malformed arrays, controlled timing, published records, dashboard transitions and damaged archives. [Quality assurance](QUALITY_ASSURANCE.md) documents regressions. Equivalent masks could share a rule error, so explicit boundary expectations matter.

These readings have no calibration, detector geometry or physical correlations. The measurements cover one machine and one pair of implementations. Scheduling, memory traffic and timer granularity can affect ratios. Peak RAM and formal accessibility compliance were outside the measurement scope. Future studies could repeat across machines, vary selectivity to examine short-circuit costs and measure peak memory separately. Within this experiment NumPy reduced median time at all four sizes while preserving every decision.
