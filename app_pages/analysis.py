import streamlit as st

from src import visualization as plots
from src.analysis import PREVIEW_LIMIT, SCATTER_LIMIT, describe, preview
from src.dashboard import chart, simulation_summary


@st.fragment
def readings():
    group = st.segmented_control("Decision filter", ["All", "Accepted", "Rejected"],
                                 default="All", required=True, key="filter")
    frame = preview(st.session_state.simulation, group)
    if frame.empty:
        st.info("No readings match this decision.")
    else:
        st.caption(f"First {len(frame):,} matching readings in ID order · Limit {PREVIEW_LIMIT}")
        st.dataframe(frame, hide_index=True, alt=f"{group} signals with measurements and decision")


st.title("Signal Analysis")
result = simulation_summary()
if result:
    a, b = st.columns(2)
    with a:
        chart(plots.scatter, "Accepted circles meet both limits. Crosses mark rejected readings.", result)
        st.caption(f"Showing {min(result.total, SCATTER_LIMIT):,} of {result.total:,} signals "
                   "in a repeatable sample. Overlapping points can hide identical readings.")
    with b:
        chart(plots.distribution, f"{result.accepted:,} accepted and {result.rejected:,} rejected.", result)
        st.caption("Full dataset · Solid intensity boundary included, dashed noise boundary excluded.")
    for column, field in zip(st.columns(2), ["Intensity", "Noise"]):
        with column:
            chart(plots.histogram, f"Full {field.lower()} counts by integer value and active cutoff.",
                  result, field)
    st.subheader("Full dataset statistics")
    st.caption("SD is population standard deviation. Empty groups have no defined statistics.")
    st.dataframe(describe(result), hide_index=True, alt="Intensity and noise statistics by decision")
    st.subheader("Signal preview")
    readings()
