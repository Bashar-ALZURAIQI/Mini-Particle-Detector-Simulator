"""Educational measurements without physical units or detector correlations."""

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from .config import MAX_VALUE, ExperimentConfig


@dataclass(frozen=True)
class Signals:
    ids: NDArray[np.int32]
    intensity: NDArray[np.uint8]
    noise: NDArray[np.uint8]


def generate_signals(config: ExperimentConfig) -> Signals:
    """Draw two independent discrete uniform samples on [0, 100] in ID order."""
    rng = np.random.default_rng(config.seed)
    return Signals(
        ids=np.arange(1, config.count + 1, dtype=np.int32),
        intensity=rng.integers(0, MAX_VALUE + 1, config.count, dtype=np.uint8),
        noise=rng.integers(0, MAX_VALUE + 1, config.count, dtype=np.uint8),
    )
