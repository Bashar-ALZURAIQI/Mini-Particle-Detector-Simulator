import numpy as np
import pytest

from src import simulator
from src.config import ExperimentConfig
from src.generator import generate_signals


@pytest.mark.parametrize("config", [
    ExperimentConfig(), ExperimentConfig(1, 0, 0, 0), ExperimentConfig(300, 123, 34.5, 60),
])
def test_summary(config):
    result = simulator.run_simulation(config)
    signals = generate_signals(config)
    expected = [
        int(x) >= config.min_intensity and int(y) < config.max_noise
        for x, y in zip(signals.intensity, signals.noise, strict=True)
    ]
    assert result.config == config
    assert result.equivalent is True
    for mask in (result.loop_mask, result.vectorized_mask):
        assert mask.dtype == np.bool_
        np.testing.assert_array_equal(mask, expected)
    assert result.accepted == sum(expected)
    assert result.total == config.count == result.accepted + result.rejected
    assert result.acceptance_percentage == pytest.approx(100 * sum(expected) / config.count)
    assert result.acceptance_percentage + result.rejection_percentage == pytest.approx(100)


def test_disagreement_stops_experiment(monkeypatch):
    monkeypatch.setattr(simulator, "classify_vectorized", lambda *args: np.array([True]))
    with pytest.raises(RuntimeError, match="disagree"):
        simulator.run_simulation(ExperimentConfig(count=1, max_noise=0))
