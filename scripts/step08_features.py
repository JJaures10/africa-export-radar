"""Step 8 — Build the clustering matrix (54 countries × 17 standardised variables).

The scale (mean, std) is computed on the 43 countries with direct data only.

Two versions: with all HS chapters, and without HS 71 (precious stones and metals),
to compare the resulting groups at step 9.

Writes data/processed/step08_features.csv and step08_features_noprecious.csv
"""

from __future__ import annotations

import pandas as pd

from aer.config import DATA_PROCESSED
from aer.features import CLIP, build_features, raw_features

for suffix in ("", "_noprecious"):
    dataset = pd.read_csv(DATA_PROCESSED / f"step06_dataset{suffix}.csv", index_col="iso3")
    raw = raw_features(dataset)
    X = build_features(dataset)
    X.round(6).to_csv(DATA_PROCESSED / f"step08_features{suffix}.csv")

    ref = raw.loc[dataset["source"] == "direct"]
    z = (raw - ref.mean()) / ref.std()
    clipped = (z.abs() > CLIP).stack()
    print(f"Version {'without HS 71' if suffix else 'all chapters'}: {X.shape[0]} countries × "
          f"{X.shape[1]} variables, {int(clipped.sum())} values clipped at ±{CLIP:g}")
    for (iso, var), _ in clipped[clipped].items():
        print(f"    {iso} {var:<26} z = {z.loc[iso, var]:+.1f}")
    assert X.notna().all().all()
