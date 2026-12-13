"""Full-run summaries and bounded views of verified signals."""

import numpy as np
import pandas as pd

from .simulator import SimulationResult

PREVIEW_LIMIT = 100
SCATTER_LIMIT = 3000


def describe(result: SimulationResult) -> pd.DataFrame:
    rows = []
    signals = result.signals
    for group, selector in (("All", slice(None)), ("Accepted", result.loop_mask),
                            ("Rejected", ~result.loop_mask)):
        for name, array in (("Intensity", signals.intensity), ("Noise", signals.noise)):
            values = array[selector]
            row = {"Group": group, "Field": name, "Count": values.size}
            if values.size:
                row.update(Min=int(values.min()), Mean=values.mean(), Median=np.median(values),
                           Max=int(values.max()), SD=values.std())
            rows.append(row)
    return pd.DataFrame(rows).round(3)


def preview(result: SimulationResult, group: str = "All") -> pd.DataFrame:
    data = result.signals
    mask = result.loop_mask
    if group == "All":
        index = slice(PREVIEW_LIMIT)
    elif group in ("Accepted", "Rejected"):
        index = np.flatnonzero(mask if group == "Accepted" else ~mask)[:PREVIEW_LIMIT]
    else:
        raise ValueError("Unknown decision filter")
    return pd.DataFrame({
        "Signal ID": data.ids[index], "Intensity": data.intensity[index],
        "Noise": data.noise[index], "Decision": np.where(mask[index], "Accepted", "Rejected"),
    })


def sample_indices(result: SimulationResult) -> np.ndarray:
    if result.total <= SCATTER_LIMIT:
        return np.arange(result.total)
    return np.random.default_rng(result.config.seed).choice(
        result.total, SCATTER_LIMIT, replace=False
    )
