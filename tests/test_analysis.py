from unittest.mock import Mock

import numpy as np
import pytest

from src import simulator
from src.analysis import SCATTER_LIMIT, describe, preview, sample_indices
from src.config import ExperimentConfig
from src.generator import generate_signals


def test_alignment_and_single_generation(monkeypatch):
    config = ExperimentConfig()
    signals = generate_signals(config)
    generate = Mock(return_value=signals)
    monkeypatch.setattr(simulator, "generate_signals", generate)
    result = simulator.run_simulation(config)
    assert result.signals is signals
    for group, mask in (("Accepted", result.loop_mask), ("Rejected", ~result.loop_mask)):
        rows = preview(result, group)
        ids = np.flatnonzero(mask)[:100]
        assert (rows["Decision"] == group).all()
        np.testing.assert_array_equal(rows["Signal ID"], ids + 1)
        np.testing.assert_array_equal(rows["Intensity"], signals.intensity[ids])
        np.testing.assert_array_equal(rows["Noise"], signals.noise[ids])
    generate.assert_called_once_with(config)
    signals.ids[10] = 1
    with pytest.raises(ValueError, match="align"):
        simulator.run_simulation(config)


def test_complete_population_and_sample():
    result = simulator.run_simulation(ExperimentConfig(1_000_000))
    stats = describe(result)
    assert stats.Count.tolist() == [result.total]*2 + [result.accepted]*2 + [result.rejected]*2
    assert stats.Mean.iloc[0] == round(result.signals.intensity.mean(), 3)
    assert len(preview(result)) == 100
    sample = sample_indices(result)
    assert len(np.unique(sample)) == SCATTER_LIMIT
    np.testing.assert_array_equal(sample, sample_indices(result))


@pytest.mark.parametrize("limit,empty", [(0, "Accepted"), (100, "Rejected")])
def test_empty_group(limit, empty):
    result = simulator.run_simulation(ExperimentConfig(1, 42, 0, limit))
    assert preview(result, empty).empty
    stats = describe(result)
    assert stats[stats.Group == empty].Mean.isna().all()
    assert sample_indices(result).tolist() == [0]
