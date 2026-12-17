"""Step 8 — Build the clustering matrix (54 countries × 17 variables).

Main: CLR of the 15 import shares + 2 standardised profile variables (see src/aer/features.py).
Also written, for comparison: the former z-score version, and the CLR version without HS 71.

Writes data/processed/step08_features.csv            (CLR, main)
       data/processed/step08_features_zscore.csv     (former method)
       data/processed/step08_features_noprecious.csv (CLR, without HS 71)
"""

from __future__ import annotations

import pandas as pd

from aer.config import DATA_PROCESSED
from aer.features import build_features

data = pd.read_csv(DATA_PROCESSED / "step06_dataset.csv", index_col="iso3")
data_np = pd.read_csv(DATA_PROCESSED / "step06_dataset_noprecious.csv", index_col="iso3")

outputs = {
    "step08_features.csv": build_features(data, "clr"),
    "step08_features_zscore.csv": build_features(data, "zscore"),
    "step08_features_noprecious.csv": build_features(data_np, "clr"),
}
for name, X in outputs.items():
    assert X.shape == (54, 17) and X.notna().all().all()
    X.round(6).to_csv(DATA_PROCESSED / name)
    print(f"{name:<34} {X.shape[0]} countries × {X.shape[1]} variables")
