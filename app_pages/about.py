import streamlit as st

st.title("About & Methodology")
st.markdown("""
**Mini Particle Detector Simulator** teaches signal selection and measurement of computational cost.
Bashar Alzuriqi developed the project in the Engineering Career Launch Program (ECLP) under Aasim's supervision.

### What a signal represents
NumPy's seeded generator draws intensity and noise independently as uniform integers from 0 to 100 inclusive.
The values have no physical calibration. This educational project has no official CERN affiliation.

### How selection works
A signal must meet or exceed the intensity minimum and fall strictly below the noise maximum.
With the defaults, (70, 19) passes and (70, 20) fails. Python loops over NumPy scalars.
NumPy compares whole arrays and combines Boolean masks. Both methods take O(n) time.
We verify shape, Boolean type and every decision in ID order. Agreement checks software consistency.

### How to read the timings
Each size uses one validated dataset. After an initial check and untimed warm-ups, Python starts
odd pairs and NumPy starts even pairs. The high-resolution wall clock covers classification and
output allocation only. Each result is checked outside timing. Throughput covers classification only.

Speedup divides the Python median by the NumPy median. Below 1×, NumPy took longer.
Time reduction is 100 × (1 − NumPy median / Python median). SD uses the population formula.
IQR subtracts the linearly interpolated 25th percentile from the 75th. Short calls are sensitive
to timer resolution, CPU load and memory caches. Timing results vary across machines and runs.

### Reproduce an experiment
Use the same signal counts, seed, cutoffs, repetitions, warm-ups and pinned software.
Experiment Results lists completed settings. Run the defaults from PowerShell with these commands.
""")
st.code(r""".\.venv\Scripts\python.exe -m src
.\.venv\Scripts\python.exe -m src --benchmark""", language="powershell")
st.caption("Python · NumPy computation · pandas tables · Matplotlib charts · Streamlit interface · pytest")
