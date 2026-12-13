"""Local Streamlit entry point."""

import streamlit as st

st.set_page_config(layout="wide", page_icon=":material/experiment:")
sections = [
    ("overview", "Overview", "space_dashboard"),
    ("lab", "Signal Lab", "experiment"),
    ("analysis", "Signal Analysis", "scatter_plot"),
    ("benchmark", "Performance Benchmark", "speed"),
    ("results", "Experiment Results", "fact_check"),
    ("about", "About & Methodology", "menu_book"),
]
page = st.navigation([
    st.Page(f"app_pages/{slug}.py", title=title, icon=f":material/{icon}:")
    for slug, title, icon in sections
])
with st.sidebar:
    st.divider()
    st.caption("SESSION STATUS")
    result = st.session_state.get("simulation")
    live = st.session_state.get("live")
    st.badge(f"{result.total:,} signals verified" if result else "No simulation yet",
             color="green" if result else "gray")
    st.badge(f"{len(live.records)} live timings" if live else "No live benchmark",
             color="blue" if live else "gray")
    st.divider()
    st.caption("Engineering Career Launch Program · ECLP")
page.run()
