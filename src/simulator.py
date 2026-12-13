"""Run a complete experiment without depending on a user interface."""

from dataclasses import dataclass, field

import numpy as np
from numpy.typing import NDArray

from .algorithms import classify_loop, classify_vectorized
from .config import ExperimentConfig
from .generator import Signals, generate_signals
from .environment import capture_environment
from .identity import Identity, completed
from .validation import validate_inputs, verify_equivalence


@dataclass(frozen=True)
class SimulationResult:
    config: ExperimentConfig
    loop_mask: NDArray[np.bool_]
    vectorized_mask: NDArray[np.bool_]
    equivalent: bool
    accepted: int
    signals: Signals | None = None  # Preserve the original five-argument constructor.
    identity: Identity = field(default_factory=lambda: completed("simulation"))
    environment: dict = field(default_factory=dict)

    @property
    def total(self) -> int:
        return self.config.count

    @property
    def rejected(self) -> int:
        return self.total - self.accepted

    @property
    def acceptance_percentage(self) -> float:
        return 100 * self.accepted / self.total

    @property
    def rejection_percentage(self) -> float:
        return 100 * self.rejected / self.total


def run_simulation(config: ExperimentConfig = ExperimentConfig()) -> SimulationResult:
    signals = generate_signals(config)
    inputs = (signals.intensity, signals.noise, config.min_intensity, config.max_noise)
    validate_inputs(*inputs)
    if (signals.ids.shape != (config.count,) or signals.intensity.size != config.count
            or signals.ids[0] != 1 or not np.all(np.diff(signals.ids) == 1)):
        raise ValueError("Signal IDs and measurements must align in order starting at 1")
    loop = classify_loop(*inputs)
    vectorized = classify_vectorized(*inputs)
    equivalent = verify_equivalence(loop, vectorized, config.count)
    return SimulationResult(config, loop, vectorized, equivalent, int(np.count_nonzero(loop)),
                            signals, environment=capture_environment(config))
