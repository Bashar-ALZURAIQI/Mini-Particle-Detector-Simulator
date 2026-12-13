import streamlit as st

from src.config import ExperimentConfig
from src.dashboard import rule, settings, simulation_summary
from src.simulator import run_simulation


def set_count(value):
    st.session_state.signal_count = value


st.title("Signal Lab")
st.write("Choose a dataset and a selection rule. Only Run Simulation creates new readings.")
previous = st.session_state.get("simulation")
defaults = previous.config if previous else ExperimentConfig()
with st.container(border=True):
    st.subheader("Simulation settings")
    st.caption("Quick sizes")
    with st.container(horizontal=True):
        for size in (1000, 10000, 100000, 1000000):
            st.button(f"{size:,}", on_click=set_count, args=(size,), key=f"preset_{size}")
    count = st.number_input("Signal count", 1, 1_000_000, defaults.count, key="signal_count",
                            persist_state="session")
    try:
        config = ExperimentConfig(count, *settings("sim_", defaults))
        st.markdown("**Proposed rule** · " + rule(config))
        if previous and config != previous.config:
            st.warning("Pending changes. Completed results below still use the previous settings.")
        if st.button("Run Simulation", type="primary", icon=":material/play_arrow:", key="simulate"):
            with st.spinner("Generating signals and verifying both classifiers…"):
                st.session_state.simulation = run_simulation(config)
            st.rerun()
    except (TypeError, ValueError, RuntimeError) as error:
        st.error(str(error))
st.subheader("Last completed simulation")
if simulation_summary():
    st.page_link("app_pages/analysis.py", label="Inspect signals and charts", icon=":material/scatter_plot:")
