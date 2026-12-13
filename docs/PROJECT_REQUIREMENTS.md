# Requirements for v1.0.0

## Synthetic signals

Generate 10,000 readings by default, with a planned maximum of 1,000,000. Use seed 42 by default. Each reading has intensity and noise in the range 0 to 100. Document the sampling distribution and endpoint behavior when implementing the generator.

## Classification

The configurable default rule is `intensity >= 70 and noise < 20`. Both implementations must return one Boolean per input in original order. Equal totals alone do not establish equivalence.

| Intensity | Noise | Expected decision |
| --- | --- | --- |
| 70 | 19 | Accept |
| 70 | 20 | Reject |
| 69 | 19 | Reject |

## Performance and reporting

- Measure both algorithms on identical inputs at 1,000, 10,000, 100,000 and 1,000,000 readings. Target 15 repetitions per algorithm per size.
- Record actual durations and summarize typical performance and variability. Document hardware and software context.
- Provide an interactive English Streamlit dashboard with configurable inputs and at least five analytical visualizations.
- Export CSV and JSON with sufficient settings and metadata to reproduce experiments.
- Provide at least 12 meaningful automated tests and document limitations.

## Interpretation

Synthetic values have no calibrated physical meaning. Timings depend on the machine and runtime conditions. Reproducing the input and decisions does not guarantee identical elapsed times.
