"""Command-line demonstration of the simulation core."""

import argparse

from .benchmark import BenchmarkConfig, run_benchmark
from .config import ExperimentConfig
from .environment import capture_environment
from .evidence import save_evidence
from .simulator import run_simulation
from .statistics import summarize


def benchmark_report(config: BenchmarkConfig, save: bool) -> None:
    environment = capture_environment(config)
    rows = run_benchmark(config)
    comparisons = summarize(rows)
    print("   Signals   Python ms    NumPy ms    Speedup     Python signals/s"
          "     NumPy signals/s    Exact match")
    for item in comparisons:
        py, npy = item.python, item.numpy
        print(f"{item.size:10,} {py.median_ms:11.6f} {npy.median_ms:11.6f}"
              f" {item.speedup:9.2f}x {py.signals_per_second:20,.0f}"
              f" {npy.signals_per_second:19,.0f}    {item.equivalent}")
    print(f"{len(rows)} timed measurements. Times are medians.")
    if save:
        save_evidence(rows, comparisons, environment)
        print("Benchmark evidence saved in results/.")


def main() -> None:
    defaults = ExperimentConfig()
    parser = argparse.ArgumentParser(
        description="Classify synthetic detector signals.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--count", type=int, help="Simulation count (normally 10,000)")
    parser.add_argument("--benchmark", action="store_true", help="Compare classifiers")
    parser.add_argument("--sizes", nargs="+", type=int, help="Benchmark signal counts")
    parser.add_argument("--repetitions", type=int, help="Timed pairs per size")
    parser.add_argument("--warmups", type=int, help="Untimed warm-up pairs per size")
    parser.add_argument("--save-evidence", action="store_true",
                        help="Replace benchmark evidence in results/")
    parser.add_argument("--seed", type=int, default=defaults.seed, help="Random seed")
    parser.add_argument("--min-intensity", type=float, default=defaults.min_intensity,
                        help="Inclusive intensity minimum")
    parser.add_argument("--max-noise", type=float, default=defaults.max_noise,
                        help="Exclusive noise maximum")
    options = vars(parser.parse_args())
    benchmark = options.pop("benchmark")
    save = options.pop("save_evidence")
    options = {key: value for key, value in options.items() if value is not None}
    if benchmark and "count" in options:
        parser.error("Use --sizes instead of --count with --benchmark")
    if not benchmark and (save or options.keys() & {"sizes", "repetitions", "warmups"}):
        parser.error("Benchmark options require --benchmark")
    try:
        if benchmark:
            benchmark_report(BenchmarkConfig(**options), save)
            return
        config = ExperimentConfig(**options)
    except (ValueError, TypeError, RuntimeError) as error:
        parser.error(str(error))

    result = run_simulation(config)
    print(f"Signals: {result.total:,} | Seed: {config.seed}")
    print(f"Rule: intensity >= {config.min_intensity} and noise < {config.max_noise}")
    print(f"Accepted: {result.accepted:,} ({result.acceptance_percentage:.4f}%)")
    print(f"Rejected: {result.rejected:,} ({result.rejection_percentage:.4f}%)")
    print(f"Exact Boolean mask agreement: {result.equivalent}")


if __name__ == "__main__":
    main()
