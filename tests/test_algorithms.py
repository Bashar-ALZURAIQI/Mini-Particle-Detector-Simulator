import numpy as np
import pytest

from src.algorithms import classify_loop, classify_vectorized
from src.config import ExperimentConfig
from src.generator import generate_signals
from src.validation import validate_inputs, verify_equivalence


@pytest.mark.parametrize("classify", [classify_loop, classify_vectorized])
@pytest.mark.parametrize("intensity, noise, thresholds, expected", [
    ([85, 21, 74, 91], [10, 13, 42, 8], (), [True, False, False, True]),
    ([70, 70, 69], [19, 20, 19], (), [True, False, False]),
    ([50, 51, 51], [0, 30, 31], (50.5, 30.5), [False, True, False]),
    ([0, 100], [99, 100], (0, 100), [True, False]),
])
def test_known_decisions(classify, intensity, noise, thresholds, expected):
    x, y = np.array(intensity), np.array(noise)
    result = classify(x, y, *thresholds)
    assert result.dtype == np.bool_
    np.testing.assert_array_equal(result, expected)
    np.testing.assert_array_equal(x, intensity)
    np.testing.assert_array_equal(y, noise)


def test_generated_equivalence():
    signals = generate_signals(ExperimentConfig())
    x, y = signals.intensity, signals.noise
    x.flags.writeable = y.flags.writeable = False
    validate_inputs(x, y, 70, 20)
    assert verify_equivalence(classify_loop(x, y), classify_vectorized(x, y), x.size)


@pytest.mark.parametrize("bad", [
    [], np.array(["10"]), np.array([True]), np.array([1j]), np.array([None]),
])
def test_invalid_types(bad):
    with pytest.raises(TypeError):
        validate_inputs(bad, np.array([0]), 70, 20)


@pytest.mark.parametrize("bad", [
    [], [1, 2], [[0]], 0, [-1], [101], [np.nan], [np.inf], [-np.inf],
])
def test_invalid_arrays(bad):
    with pytest.raises(ValueError):
        validate_inputs(np.array([1]), np.array(bad), 70, 20)


def test_invalid_threshold():
    with pytest.raises(ValueError, match="max_noise"):
        validate_inputs(np.array([1]), np.array([1]), 70, np.nan)


def test_same_count_different_decisions():
    mask = np.array([True, False])
    with pytest.raises(RuntimeError, match="signal ID 1"):
        verify_equivalence(mask, mask[::-1], 2)


def test_invalid_masks():
    with pytest.raises(TypeError, match="Boolean"):
        verify_equivalence(np.array([1]), np.array([True]), 1)
    for mask in (np.array([[True]]), np.array([True, False])):
        with pytest.raises(ValueError, match="shape"):
            verify_equivalence(mask, mask, 1)
