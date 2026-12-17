"""Turn the assembled dataset into the matrix the clustering algorithm reads.

Main method (since step 9): CLR — centred log-ratio (Aitchison).
The 15 import shares are COMPOSITIONAL data: they always add up to 100 %, so they are not
independent and an ordinary (Euclidean) distance between them is misleading. The CLR
transformation  clr(x)_i = log(x_i) - mean_j log(x_j)  turns them into ordinary coordinates;
the Euclidean distance between CLR vectors is the Aitchison distance. It compares RATIOS
between product families (e.g. "twice as much cereal as fuel"), not raw percentages.
Result on our data: clusters much more stable (0.78 vs 0.54) and better separated.

Profile variables (log GDP per capita, log population) are standardised (z-score) so that
they weigh like the other variables. The scale is computed on the countries with DIRECT data.

Former method, kept for comparison ("zscore"): standardised raw shares, clipped at ±3.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

PROFILE = {"log_gdp_per_capita": "gdp_per_capita", "log_population": "population"}
CLIP = 3.0


def shares(dataset: pd.DataFrame) -> pd.DataFrame:
    return dataset[[c for c in dataset.columns if c.startswith("share_")]]


def profile(dataset: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame({new: np.log(dataset[old]) for new, old in PROFILE.items()})


def raw_features(dataset: pd.DataFrame) -> pd.DataFrame:
    """The variables before any scaling: 15 shares + 2 log-transformed profile variables."""
    return shares(dataset).join(profile(dataset))


def clr(s: pd.DataFrame, eps: float = 1e-4) -> pd.DataFrame:
    """Centred log-ratio. Tiny shares are floored at `eps` (log(0) does not exist)."""
    s = s.clip(lower=eps)
    s = s.div(s.sum(axis=1), axis=0)
    logs = np.log(s)
    return logs.sub(logs.mean(axis=1), axis=0).add_prefix("clr_").rename(
        columns=lambda c: c.replace("clr_share_", "clr_"))


def standardise(raw: pd.DataFrame, clip: float | None = CLIP,
                reference: pd.Index | None = None) -> pd.DataFrame:
    """z-score. Mean and std are computed on `reference` rows only (default: all rows),
    so that less reliable countries (mirror data) do not shape the scale."""
    ref = raw if reference is None else raw.loc[reference]
    z = (raw - ref.mean()) / ref.std()
    return z.clip(-clip, clip) if clip else z


def build_features(dataset: pd.DataFrame, method: str = "clr") -> pd.DataFrame:
    direct = dataset.index[dataset["source"] == "direct"]
    if method == "clr":
        return clr(shares(dataset)).join(standardise(profile(dataset), None, direct))
    if method == "zscore":
        return standardise(raw_features(dataset), CLIP, direct)
    raise ValueError(method)
