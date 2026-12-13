"""Shared Streamlit presentation for completed runs."""

from io import BytesIO

import pandas as pd
import streamlit as st

from .baseline import load_baseline
from .visualization import PLOT_LOCK

PUBLISHED = "Published baseline — December 13, 2026"
LIVE = "Live benchmark — current session"


def baseline():
    try:
        return load_baseline()
    except ValueError as error:
        st.warning(str(error))
        return None


def chart(builder, alt, *args):
    with PLOT_LOCK:
        fig = builder(*args)
        try:
            # Keep labels legible in laptop-width cards without changing report exports.
            fig.set_size_inches(5.6, 3.9)
            buffer = BytesIO()
            fig.savefig(buffer, format="png", dpi=130, facecolor="white")
            st.image(buffer, width="stretch", alt=alt)
        finally:
            fig.clear()


def rule(config):
    return (f"Seed **{config.seed}** · Intensity **≥ {config.min_intensity:g}** "
            f"and noise **< {config.max_noise:g}**")


def simulation_summary():
    result = st.session_state.get("simulation")
    if result is None:
        st.info("No simulation yet. Open Signal Lab, choose settings and select Run Simulation.")
        return None
    st.markdown(rule(result.config))
    for column, (label, value, icon) in zip(st.columns(4), [
        ("Total signals", f"{result.total:,}", "sensors"),
        ("Accepted", f"{result.accepted:,}", "check_circle"),
        ("Rejected", f"{result.rejected:,}", "cancel"),
        ("Acceptance rate", f"{result.acceptance_percentage:.2f}%", "percent"),
    ]):
        column.metric(label, value, border=True, icon=f":material/{icon}:")
    st.badge("Exact match across both Boolean masks", icon=":material/verified:", color="green")
    return result


def comparison_table(run):
    rows = [{"Signals": f"{c.size:,}", "Python (ms)": f"{c.python.median_ms:.6f}",
             "NumPy (ms)": f"{c.numpy.median_ms:.6f}", "Speedup": f"{c.speedup:.2f}×",
             "Reduction": f"{c.reduction_percent:.2f}%"} for c in run.comparisons]
    st.dataframe(pd.DataFrame(rows), hide_index=True,
                 alt="Median times, speedup and time reduction by dataset size")


def benchmark_summary(run, details=True):
    c = run.config
    st.markdown(rule(c))
    st.caption(f"{c.repetitions} repetitions · {c.warmups} warm-ups per method and size "
               f"· {len(run.records)} timed observations · All masks matched exactly")
    comparison_table(run)
    if details:
        timing_table(run)


def timing_table(run):
    rows = []
    for item in run.comparisons:
        for method, values in (("Python", item.python), ("NumPy", item.numpy)):
            rows.append({"Signals": f"{item.size:,}", "Method": method,
                         "Signals/s": f"{values.signals_per_second:,.0f}",
                         **{label: f"{value:.6f}" for label, value in [
                             ("Min", values.min_ms), ("Mean", values.mean_ms),
                             ("Max", values.max_ms), ("SD", values.std_ms),
                             ("IQR", values.iqr_ms)]}})
    st.caption("Classification throughput and timing statistics in milliseconds")
    st.dataframe(pd.DataFrame(rows), hide_index=True,
                 alt="Classification throughput, range, mean and variability per algorithm")


def settings(prefix, config):
    columns = st.columns(3)
    seed = columns[0].number_input("Random seed", 0, value=config.seed, key=prefix+"seed",
                                   persist_state="session")
    low = columns[1].number_input("Minimum intensity (inclusive)", 0., 100.,
                                 float(config.min_intensity), .5, key=prefix+"low",
                                 persist_state="session")
    high = columns[2].number_input("Maximum noise (exclusive)", 0., 100.,
                                  float(config.max_noise), .5, key=prefix+"high",
                                  persist_state="session")
    # Keep integer thresholds identical to the default benchmark's scalar types.
    return seed, int(low) if low.is_integer() else low, int(high) if high.is_integer() else high
