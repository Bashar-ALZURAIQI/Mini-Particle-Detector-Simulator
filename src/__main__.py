"""Command-line demonstration of the simulation core."""

import argparse

from .config import ExperimentConfig
from .simulator import run_simulation


def main() -> None:
    defaults = ExperimentConfig()
    parser = argparse.ArgumentParser(
        description="Classify synthetic detector signals.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--count", type=int, default=defaults.count, help="Signal count")
    parser.add_argument("--seed", type=int, default=defaults.seed, help="Random seed")
    parser.add_argument("--min-intensity", type=float, default=defaults.min_intensity,
                        help="Inclusive intensity minimum")
    parser.add_argument("--max-noise", type=float, default=defaults.max_noise,
                        help="Exclusive noise maximum")
    try:
        config = ExperimentConfig(**vars(parser.parse_args()))
    except (ValueError, TypeError) as error:
        parser.error(str(error))

    result = run_simulation(config)
    print(f"Signals: {result.total:,} | Seed: {config.seed}")
    print(f"Rule: intensity >= {config.min_intensity} and noise < {config.max_noise}")
    print(f"Accepted: {result.accepted:,} ({result.acceptance_percentage:.4f}%)")
    print(f"Rejected: {result.rejected:,} ({result.rejection_percentage:.4f}%)")
    print(f"Exact Boolean mask agreement: {result.equivalent}")


if __name__ == "__main__":
    main()
