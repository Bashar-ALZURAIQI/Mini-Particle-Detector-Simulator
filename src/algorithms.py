"""Classification kernels for prevalidated, aligned measurements."""

import numpy as np
from numpy.typing import NDArray


def classify_loop(
    intensity: NDArray, noise: NDArray, min_intensity: float = 70, max_noise: float = 20
) -> NDArray[np.bool_]:
    """Evaluate the rule one reading at a time, preserving input order."""
    mask = np.empty(intensity.size, dtype=np.bool_)
    for i in range(intensity.size):
        mask[i] = intensity[i] >= min_intensity and noise[i] < max_noise
    return mask


def classify_vectorized(
    intensity: NDArray, noise: NDArray, min_intensity: float = 70, max_noise: float = 20
) -> NDArray[np.bool_]:
    """Combine both comparisons in the output buffer."""
    mask = intensity >= min_intensity
    mask &= noise < max_noise
    return mask
