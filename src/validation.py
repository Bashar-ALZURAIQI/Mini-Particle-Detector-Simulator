"""Check inputs before classification and decisions before reporting."""

import numpy as np
from numpy.typing import NDArray

from .config import MAX_VALUE, validate_thresholds


def validate_inputs(
    intensity: NDArray, noise: NDArray, min_intensity: float, max_noise: float
) -> None:
    validate_thresholds(min_intensity, max_noise)
    for name, values in (("intensity", intensity), ("noise", noise)):
        if not isinstance(values, np.ndarray) or values.dtype.kind not in "iuf":
            raise TypeError(f"{name} must be a real numeric NumPy array")
        if values.ndim != 1 or values.size == 0:
            raise ValueError(f"{name} must be one-dimensional and nonempty")
        # Ordinary min/max propagate NaN, which fails the range check.
        if not (values.min() >= 0 and values.max() <= MAX_VALUE):
            raise ValueError(f"{name} must contain finite values in [0, {MAX_VALUE}]")
    if intensity.size != noise.size:
        raise ValueError("Intensity and noise lengths must match")


def verify_equivalence(loop: NDArray, vectorized: NDArray, count: int) -> bool:
    """Reject malformed masks even when both implementations make the same error."""
    for name, mask in (("loop", loop), ("vectorized", vectorized)):
        if not isinstance(mask, np.ndarray) or mask.dtype != np.bool_:
            raise TypeError(f"{name} mask must be a Boolean NumPy array")
        if mask.shape != (count,):
            raise ValueError(f"{name} mask must have shape ({count},)")
    if not np.array_equal(loop, vectorized):
        index = int(np.argmax(loop != vectorized))
        raise RuntimeError(f"Classifiers disagree at signal ID {index + 1}")
    return True
