import numpy as np
import pytest

from src.config import ExperimentConfig
from src.generator import generate_signals


def test_defaults_and_samples():
    config = ExperimentConfig()
    assert config == ExperimentConfig(10_000, 42, 70, 20)
    signals = generate_signals(config)
    assert signals.ids.dtype == np.int32
    np.testing.assert_array_equal(signals.ids, np.arange(1, 10_001))
    for values in (signals.intensity, signals.noise):
        assert values.shape == (10_000,)
        assert values.dtype == np.uint8
        assert (values.min(), values.max()) == (0, 100)
    assert not np.array_equal(signals.intensity, signals.noise)


def test_seed_replay():
    a, b, c = [generate_signals(ExperimentConfig(seed=s)) for s in (0, 0, 1)]
    for field in ("intensity", "noise"):
        assert np.array_equal(getattr(a, field), getattr(b, field))
        assert not np.array_equal(getattr(a, field), getattr(c, field))


@pytest.mark.parametrize("count", [1, 1_000_000])
def test_count_limits(count):
    signals = generate_signals(ExperimentConfig(count=count))
    assert signals.ids.size == signals.intensity.size == signals.noise.size == count
    assert signals.ids[-1] == count


@pytest.mark.parametrize("field, value", [
    ("count", 0), ("count", 1_000_001), ("seed", -1),
    ("min_intensity", -0.1), ("max_noise", 101),
    ("min_intensity", np.nan), ("max_noise", np.inf), ("max_noise", -np.inf),
])
def test_invalid_value(field, value):
    with pytest.raises(ValueError, match=field):
        ExperimentConfig(**{field: value})


@pytest.mark.parametrize("field", ["count", "seed", "min_intensity", "max_noise"])
@pytest.mark.parametrize("value", [True, "42", None])
def test_invalid_type(field, value):
    with pytest.raises(TypeError, match=field):
        ExperimentConfig(**{field: value})


@pytest.mark.parametrize("field", ["count", "seed"])
def test_integer_required(field):
    with pytest.raises(TypeError, match=field):
        ExperimentConfig(**{field: 1.5})
