import shutil

import pytest

from src.baseline import EVIDENCE, load_baseline


def test_published_run():
    run = load_baseline()
    assert len(run.records) == 120
    assert [c.python.median_ms for c in run.comparisons] == [.124, 2.0986, 11.7424, 119.0248]
    assert [c.numpy.median_ms for c in run.comparisons] == [.0022, .0163, .041, .4962]
    assert [round(c.speedup, 2) for c in run.comparisons] == [56.36, 128.75, 286.4, 239.87]


@pytest.mark.parametrize("file", ["benchmark_raw.csv", "benchmark_summary.csv", "environment.json"])
def test_missing_or_invalid(tmp_path, file):
    with pytest.raises(ValueError, match="evidence"):
        load_baseline(tmp_path)
    shutil.copytree(EVIDENCE, tmp_path, dirs_exist_ok=True)
    (tmp_path / file).write_text("invalid")
    with pytest.raises(ValueError, match="evidence"):
        load_baseline(tmp_path)
