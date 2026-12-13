"""Paired classification measurements on a single validated dataset per size."""

import time
from dataclasses import dataclass, field

from .algorithms import classify_loop, classify_vectorized
from .config import ExperimentConfig
from .generator import generate_signals
from .validation import validate_inputs, verify_equivalence


@dataclass(frozen=True)
class BenchmarkConfig:
    sizes: tuple[int, ...] = (1_000, 10_000, 100_000, 1_000_000)
    repetitions: int = 15
    warmups: int = 3
    seed: int = 42
    min_intensity: float = 70
    max_noise: float = 20

    def __post_init__(self) -> None:
        if not isinstance(self.sizes, (tuple, list)) or not self.sizes:
            raise ValueError("sizes must be a nonempty sequence of signal counts")
        object.__setattr__(self, "sizes", tuple(self.sizes))
        for size in self.sizes:
            self.experiment(size)
        if len(set(self.sizes)) != len(self.sizes):
            raise ValueError("sizes must be unique")
        for name, minimum in (("repetitions", 1), ("warmups", 0)):
            value = getattr(self, name)
            if type(value) is not int or value < minimum:
                raise ValueError(f"{name} must be an integer >= {minimum}")

    def experiment(self, size: int) -> ExperimentConfig:
        return ExperimentConfig(size, self.seed, self.min_intensity, self.max_noise)


@dataclass(frozen=True)
class Measurement:
    size: int
    algorithm: str
    repetition: int
    order: int
    elapsed_ns: int
    seed: int
    min_intensity: float
    max_noise: float
    equivalent: bool
    elapsed_ms: float = field(init=False)

    def __post_init__(self) -> None:
        if type(self.elapsed_ns) is not int or self.elapsed_ns <= 0:
            raise ValueError("Elapsed nanoseconds must be a positive integer")
        object.__setattr__(self, "elapsed_ms", self.elapsed_ns / 1_000_000)


def _measure(classifier, inputs):
    start = time.perf_counter_ns()
    mask = classifier(*inputs)
    stop = time.perf_counter_ns()
    return mask, stop - start


def _run_size(config: BenchmarkConfig, size: int) -> list[Measurement]:
    signals = generate_signals(config.experiment(size))
    inputs = (signals.intensity, signals.noise, config.min_intensity, config.max_noise)
    validate_inputs(*inputs)
    reference = classify_loop(*inputs)
    verify_equivalence(reference, classify_vectorized(*inputs), size)

    kernels = (("Python", classify_loop), ("NumPy", classify_vectorized))
    for index in range(config.warmups):
        for _, classifier in (kernels if index % 2 == 0 else kernels[::-1]):
            verify_equivalence(reference, classifier(*inputs), size)

    records = []
    for repetition in range(1, config.repetitions + 1):
        sequence = kernels if repetition % 2 else kernels[::-1]
        pair = []
        for order, (name, classifier) in enumerate(sequence, start=1):
            mask, elapsed = _measure(classifier, inputs)
            pair.append((name, order, mask, elapsed))
        for name, order, mask, elapsed in pair:
            equivalent = verify_equivalence(reference, mask, size)
            records.append(Measurement(
                size, name, repetition, order, elapsed, config.seed,
                config.min_intensity, config.max_noise, equivalent,
            ))
    return records


def run_benchmark(config: BenchmarkConfig = BenchmarkConfig()) -> list[Measurement]:
    return [row for size in config.sizes for row in _run_size(config, size)]
