import matplotlib
matplotlib.use("Agg")
import pytest
from matplotlib.backends.backend_agg import FigureCanvasAgg

from src import visualization as plots
from src.benchmark import BenchmarkConfig, run_benchmark
from src.config import ExperimentConfig
from src.simulator import run_simulation
from src.statistics import summarize


@pytest.mark.parametrize("n,limit", [(1, 0), (1, 100), (10000, 20)])
def test_signal_figures(n, limit):
    result = run_simulation(ExperimentConfig(n, 42, 70 if n > 1 else 0, limit))
    figures = [plots.distribution(result), plots.scatter(result),
               plots.histogram(result, "Intensity"), plots.histogram(result, "Noise")]
    for fig in figures:
        FigureCanvasAgg(fig).draw()
        assert fig.axes[0].get_title(loc="left")
    assert sum(len(c.get_offsets()) for c in figures[1].axes[0].collections) == min(n, 3000)
    assert figures[2].axes[0].lines[0].get_xdata()[0] == result.config.min_intensity
    assert figures[3].axes[0].lines[0].get_linestyle() == "--"
    assert figures[3].axes[0].lines[0].get_xdata()[0] == limit
    assert sum(p.get_height() for p in figures[2].axes[0].patches) == n


@pytest.mark.parametrize("empty", [True, False])
def test_performance_figures(empty):
    rows = [] if empty else run_benchmark(BenchmarkConfig((50, 500), 3, 0))
    comparisons = [] if empty else summarize(rows)
    for fig in (plots.medians(comparisons), plots.variability(comparisons, rows),
                plots.speedup(comparisons)):
        FigureCanvasAgg(fig).draw()
        assert fig.axes[0].get_xlabel()
    if rows:
        assert plots.medians(comparisons).axes[0].get_yscale() == "log"
        assert len(plots.variability(comparisons, rows).axes[0].patches) == 4
