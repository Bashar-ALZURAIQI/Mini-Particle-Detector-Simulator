from streamlit.testing.v1 import AppTest

from src import downloads
from src.dashboard import LIVE
from src.reproducibility import verify_archive


def test_prepare_save_and_replace(monkeypatch, tmp_path):
    root = tmp_path / "experiments"
    monkeypatch.setattr(downloads, "ROOT", root)
    app = AppTest.from_file("../app.py", default_timeout=45).run()
    app.switch_page("app_pages/results.py").run()
    assert not app.download_button and not root.exists()
    app.switch_page("app_pages/lab.py").run()
    app.button(key="simulate").click().run()
    run = app.session_state.simulation
    uid = run.identity.experiment_id
    app.switch_page("app_pages/results.py").run()
    app.button(key=f"build_{uid}").click().run()
    assert not app.exception and len(app.download_button) == 2
    assert not root.exists()
    app.button(key=f"save_{uid}").click().run()
    assert app.success and app.session_state.simulation is run
    path = root / f"simulation-{uid}" / "experiment.zip"
    assert verify_archive(path)["experiment_id"] == uid
    app.button(key=f"save_{uid}").click().run()
    assert app.warning and len(list(root.iterdir())) == 1
    app.switch_page("app_pages/lab.py").run()
    app.button(key="simulate").click().run()
    app.switch_page("app_pages/results.py").run()
    assert not app.download_button and app.session_state.simulation.identity != run.identity


def test_benchmark_source(monkeypatch, tmp_path):
    monkeypatch.setattr(downloads, "ROOT", tmp_path / "experiments")
    app = AppTest.from_file("../app.py", default_timeout=45).run()
    app.switch_page("app_pages/results.py").run()
    app.button[0].click().run()
    assert not app.exception and len(app.download_button) == 2
    assert "live" not in app.session_state
    app.segmented_control(key="export_source").set_value(LIVE).run()
    assert not app.download_button and app.info
