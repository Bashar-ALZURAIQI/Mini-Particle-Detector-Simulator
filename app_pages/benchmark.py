import streamlit as st

from src import visualization as plots
from src.baseline import BenchmarkRun
from src.benchmark import BenchmarkConfig, run_benchmark
from src.dashboard import LIVE, PUBLISHED, baseline, benchmark_summary, chart, settings, timing_table
from src.environment import capture_environment
from src.statistics import summarize

st.title("Performance Benchmark")
st.write("Compare classification only. Machine load, software and timer resolution affect each run.")
source = st.segmented_control("Benchmark source", [PUBLISHED, LIVE], default=PUBLISHED,
                              required=True, key="source", persist_state="session")
if source == PUBLISHED:
    run = baseline()
else:
    run = st.session_state.get("live")
    defaults = run.config if run else BenchmarkConfig()
    with st.form("timing", enter_to_submit=False):
        st.subheader("Live settings")
        options = sorted(set(BenchmarkConfig().sizes) | set(defaults.sizes))
        sizes = st.multiselect("Signal counts · type a custom size and press Enter",
                               [str(n) for n in options],
                               default=[str(n) for n in defaults.sizes], accept_new_options=True,
                               max_selections=6, key="sizes")
        a, b = st.columns(2)
        reps = a.number_input("Repetitions per method", 1, 30, defaults.repetitions, key="reps")
        warm = b.number_input("Warm-ups per method", 0, 10, defaults.warmups, key="warm")
        params = settings("bench_", defaults)
        submitted = st.form_submit_button("Run Benchmark", type="primary", key="measure",
                                          icon=":material/play_arrow:")
        st.caption("Edits apply only on submission. Large runs can take several seconds.")
    if submitted:
        try:
            if not all(n.isdecimal() for n in sizes):
                raise ValueError("Enter whole signal counts from 1 to 1,000,000.")
            config = BenchmarkConfig(tuple(sorted(map(int, sizes))), reps, warm, *params)
            with st.spinner("Warming up and timing alternating pairs…", show_time=True):
                environment = capture_environment(config)
                records = run_benchmark(config)
                run = BenchmarkRun(config, records, summarize(records), environment)
                st.session_state.live = run
            st.rerun()
        except (ValueError, TypeError, RuntimeError) as error:
            st.error(str(error))
    if run is None:
        st.info("No live timings yet. Submit the settings above to start a benchmark.")

if run:
    st.subheader("Completed run")
    benchmark_summary(run, details=False)
    left, right = st.columns(2)
    with left:
        chart(plots.medians, "Median classification times in milliseconds on a log scale.", run.comparisons)
    with right:
        chart(plots.speedup, "Ratios above one indicate lower NumPy median time.", run.comparisons)
    st.subheader("Variation across repetitions")
    a, b = st.columns([1, 1.3], vertical_alignment="center")
    with a:
        chart(plots.variability, "All measured times grouped by method and signal count.",
              run.comparisons, run.records)
    with b:
        timing_table(run)
        st.caption("Boxes span the middle 50%. Whiskers reach observations within 1.5 IQR. "
                   "Points beyond them remain in the statistics.")
