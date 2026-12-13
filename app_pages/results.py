import streamlit as st

from src.dashboard import LIVE, PUBLISHED, baseline, benchmark_summary, simulation_summary
from src.downloads import export_controls

st.title("Experiment Results")
st.subheader("Completed simulation")
simulation = simulation_summary()
if simulation:
    export_controls(simulation)
st.divider()
st.subheader("Benchmark results")
source = st.segmented_control("Choose a benchmark to inspect and export", [PUBLISHED, LIVE],
                              default=PUBLISHED, required=True, key="export_source",
                              persist_state="session")
run = baseline() if source == PUBLISHED else st.session_state.get("live")
if run:
    benchmark_summary(run)
    with st.expander("Hardware, software and configuration"):
        st.json(run.environment)
    if source == PUBLISHED:
        st.caption("Read-only evidence · benchmark_raw.csv · benchmark_summary.csv · environment.json")
    export_controls(run)
elif source == LIVE:
    st.info("Run a live comparison in Performance Benchmark to see session results.")
