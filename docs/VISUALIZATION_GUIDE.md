# Reading the seven charts

## Signal Analysis

- **Signal selection** plots intensity horizontally and noise vertically. The shaded region satisfies both rules. A point on the solid intensity line passes that condition, while a point on the dashed noise line fails. Teal circles indicate acceptance and rust crosses indicate rejection. Above 3,000 readings the plot uses a deterministic sample without replacement. Overlap and sampling can hide rare decisions.
- **Classification decisions** counts the full verified masks. A zero bar means that no readings belong to that group. Its descriptive statistics remain undefined.
- **Intensity distribution** counts every reading in one bin per integer. The solid line shows the inclusive minimum.
- **Noise distribution** uses the same binning. The dashed line marks the exclusive maximum. A signal must pass both limits, so one histogram alone cannot predict the accepted count.

## Performance Benchmark

- **Median classification time** compares Python circles and NumPy squares at the selected sizes. Each major step on the logarithmic time axis represents a factor of ten. Horizontal positions are discrete dataset categories.
- **NumPy speedup** divides Python median time by NumPy median time. The dashed reference is 1×. Below it, NumPy took longer and the reported time reduction is negative.
- **Timing variability** uses the raw timings from the displayed run. Each box spans the middle half of observations, with a median line. Whiskers reach the most extreme readings within 1.5 interquartile ranges from the box. Other points remain visible and included. With one repetition the box collapses to a line. The time axis is logarithmic.

The tables use milliseconds, population standard deviation and linear quartile interpolation. Signals per second covers classification alone. Timing variation depends on hardware, system load and software. Exact agreement compares Boolean decisions and cannot establish physical accuracy.
