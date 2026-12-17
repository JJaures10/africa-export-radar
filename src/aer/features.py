"""Turn the assembled dataset into the matrix the clustering algorithm reads.

Why each transformation:
- log of GDP per capita and population: values span several orders of magnitude
  (0.1 to 219 million people); the log compares them by order of magnitude.
- standardisation (z-score): each variable gets mean 0 and standard deviation 1, so a
  family that varies from 0 to 10 % (fertilizers) counts as much as one from 1 to 43 %
  (fuels). Without it, the biggest families would decide the groups alone.
- clipping at ±3: a value more than 3 standard deviations away is set to ±3, so one
  atypical country (e.g. Djibouti's vegetable oils) cannot pull a whole group towards it.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

PROFILE = {"log_gdp_per_capita": "gdp_per_capita", "log_population": "population"}
CLIP = 3.0


def raw_features(dataset: pd.DataFrame) -> pd.DataFrame:
    """The variables before scaling: 15 import shares + 2 log-transformed profile variables."""
    shares = dataset[[c for c in dataset.columns if c.startswith("share_")]]
    profile = pd.DataFrame({new: np.log(dataset[old]) for new, old in PROFILE.items()})
    return shares.join(profile)


def standardise(raw: pd.DataFrame, clip: float | None = CLIP,
                reference: pd.Index | None = None) -> pd.DataFrame:
    """z-score. Mean and std are computed on `reference` rows only (default: all rows),
    so that less reliable countries (mirror data) do not shape the scale."""
    ref = raw if reference is None else raw.loc[reference]
    z = (raw - ref.mean()) / ref.std()
    return z.clip(-clip, clip) if clip else z


def build_features(dataset: pd.DataFrame, clip: float | None = CLIP) -> pd.DataFrame:
    direct = dataset.index[dataset["source"] == "direct"]
    return standardise(raw_features(dataset), clip, reference=direct)
