import streamlit as st

from src import visualization as plots
from src.dashboard import LIVE, PUBLISHED, baseline, chart, comparison_table, simulation_summary

st.badge("Scientific computing lab", icon=":material/science:", color="blue")
st.title("Mini Particle Detector Simulator")
st.write("Select synthetic signals by intensity and noise, then compare Python and NumPy on the same readings.")
st.subheader("Latest simulation")
simulation_summary()
st.page_link("app_pages/lab.py", label="Open Signal Lab", icon=":material/arrow_forward:")
live = st.session_state.get("live")
run = live or baseline()
if run:
    st.subheader(LIVE if live else PUBLISHED)
    left, right = st.columns([1, 1.15], vertical_alignment="center")
    with left:
        chart(plots.medians, "Median classification times on a log scale. Exact values follow.", run.comparisons)
    with right:
        st.markdown("**Median classification time**")
        comparison_table(run)
        st.caption(f"{len(run.records)} timed calls · Exact mask agreement · Machine-specific timings")
        st.page_link("app_pages/benchmark.py", label="Explore performance", icon=":material/speed:")
st.caption("Educational synthetic data only. No physical detector model or official CERN affiliation.")
