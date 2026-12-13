import matplotlib
matplotlib.use("Agg")
from streamlit.testing.v1 import AppTest

from src.dashboard import LIVE, PUBLISHED


def page(app, name):
    app.switch_page(f"app_pages/{name}.py").run()
    assert not app.exception
    return app


def startup():
    app = AppTest.from_file("../app.py", default_timeout=30).run()
    assert not app.exception and app.title[0].value == "Mini Particle Detector Simulator"
    assert "simulation" not in app.session_state and "live" not in app.session_state
    assert app.dataframe[0].value["Speedup"].tolist() == ["56.36×", "128.75×", "286.40×", "239.87×"]
    return app


def test_session_and_analysis():
    app = page(startup(), "lab")
    app.button(key="simulate").click().run()
    first = app.session_state.simulation
    assert first.accepted == 621
    app.number_input(key="sim_high").set_value(0.0).run()
    assert app.warning and app.session_state.simulation is first
    app.button(key="preset_1000000").click().run()
    app.button(key="simulate").click().run()
    result = app.session_state.simulation
    assert result.total == 1_000_000 and result.accepted == 0
    page(app, "analysis")
    assert len(app.dataframe[-1].value) == 100
    assert any("3,000 of 1,000,000" in c.value for c in app.caption)
    app.segmented_control(key="filter").set_value("Accepted").run()
    assert app.info and not app.exception
    page(app, "results")
    assert app.session_state.simulation is result
    page(app, "about")


def test_live_benchmark_isolation():
    app = page(startup(), "benchmark")
    assert "live" not in app.session_state
    app.segmented_control(key="source").set_value(LIVE).run()
    app.multiselect(key="sizes").set_value(["1000", "10000"])
    app.number_input(key="reps").set_value(2)
    app.number_input(key="warm").set_value(0)
    app.button(key="measure").click().run()
    assert not app.exception
    run = app.session_state.live
    assert len(run.records) == 8 and all(r.equivalent for r in run.records)
    app.segmented_control(key="source").set_value(PUBLISHED).run()
    assert len(app.dataframe[0].value) == 4
    page(app, "results")
    assert app.session_state.live is run and "simulation" not in app.session_state


def test_custom_size_and_invalid_submission():
    app = page(startup(), "benchmark")
    app.segmented_control(key="source").set_value(LIVE).run()
    app.multiselect(key="sizes").set_value(["2750"])
    app.number_input(key="reps").set_value(2)
    app.button(key="measure").click().run()
    assert not app.exception and app.session_state.live.config.sizes == (2750,)
    completed = app.session_state.live
    app.multiselect(key="sizes").set_value([])
    app.button(key="measure").click().run()
    assert not app.exception and app.error and app.session_state.live is completed
