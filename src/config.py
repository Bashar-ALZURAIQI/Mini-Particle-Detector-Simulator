"""Shared experiment settings and scalar constraints."""

from dataclasses import dataclass

MAX_SIGNALS = 1_000_000
MAX_VALUE = 100


def validate_thresholds(min_intensity: float, max_noise: float) -> None:
    for name, value in (("min_intensity", min_intensity), ("max_noise", max_noise)):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} must be a real number")
        if not 0 <= value <= MAX_VALUE:
            raise ValueError(f"{name} must be finite and between 0 and {MAX_VALUE}")


@dataclass(frozen=True, slots=True)
class ExperimentConfig:
    count: int = 10_000
    seed: int = 42
    min_intensity: float = 70
    max_noise: float = 20

    def __post_init__(self) -> None:
        for name in ("count", "seed"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, int):
                raise TypeError(f"{name} must be an integer")
        if not 1 <= self.count <= MAX_SIGNALS:
            raise ValueError(f"count must be between 1 and {MAX_SIGNALS}")
        if self.seed < 0:
            raise ValueError("seed must be non-negative")
        validate_thresholds(self.min_intensity, self.max_noise)
