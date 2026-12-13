import streamlit as st

from src.dashboard import LIVE, PUBLISHED, baseline, benchmark_summary, simulation_summary

st.title("Experiment Results")
st.subheader("Completed simulation")
simulation_summary()
st.divider()
st.subheader(LIVE)
live = st.session_state.get("live")
if live:
    benchmark_summary(live)
    with st.expander("Live hardware, software and configuration"):
        st.json(live.environment)
else:
    st.info("Run a live comparison in Performance Benchmark to see session results.")
st.divider()
st.subheader(PUBLISHED)
published = baseline()
if published:
    benchmark_summary(published)
    with st.expander("Published hardware, software and configuration"):
        st.json(published.environment)
    st.caption("Read-only evidence · benchmark_raw.csv · benchmark_summary.csv · environment.json")
