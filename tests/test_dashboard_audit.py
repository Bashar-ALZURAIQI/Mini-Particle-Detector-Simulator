from pathlib import Path

from streamlit.testing.v1 import AppTest

from src import dashboard, downloads


def start():
    return AppTest.from_file("../app.py", default_timeout=45).run()


def test_missing_evidence_and_both_filters(monkeypatch):
    def missing():
        raise ValueError("Published evidence is missing")

    monkeypatch.setattr(dashboard, "load_baseline", missing)
    app = start()
    assert app.warning and app.info and not app.exception
    app.switch_page("app_pages/lab.py").run()
    app.button(key="preset_1000").click().run()
    app.number_input(key="sim_seed").set_value(123)
    app.number_input(key="sim_low").set_value(34.5)
    app.number_input(key="sim_high").set_value(60.)
    app.button(key="simulate").click().run()
    run = app.session_state.simulation
    assert run.total == 1000 and run.config.seed == 123 and run.config.min_intensity == 34.5
    app.switch_page("app_pages/analysis.py").run()
    for group in ("Accepted", "Rejected"):
        app.segmented_control(key="filter").set_value(group).run()
        assert not app.exception and app.session_state.simulation is run
        frame = app.dataframe[-1].value
        assert len(frame) == 100 and set(frame.Decision) == {group}


def test_expired_individual_file(monkeypatch, tmp_path):
    monkeypatch.setattr(downloads, "ROOT", tmp_path / "experiments")
    app = start().switch_page("app_pages/results.py").run()
    app.button[0].click().run()
    item = app.session_state.prepared_benchmark_published
    (item[2].parent / "benchmark_raw.csv").unlink()
    app.run()
    assert not app.exception and app.warning and not app.download_button
    assert not Path(item[1].name).exists()


def test_denied_save(monkeypatch, tmp_path):
    def denied(*args):
        raise PermissionError("No write access")

    monkeypatch.setattr(downloads, "ROOT", tmp_path / "experiments")
    monkeypatch.setattr(downloads, "save_locally", denied)
    app = start().switch_page("app_pages/results.py").run()
    app.button[1].click().run()
    assert app.error and not app.exception and not app.success
    assert len(app.download_button) == 2
