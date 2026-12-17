"""Step 9 — Group African countries by import structure.

Variables: CLR of the 15 import shares + log GDP per capita + log population (step 8).

1. Choose the number of groups k on the 43 countries with DIRECT data (reliable):
   elbow, silhouette, Davies-Bouldin, stability, k-means vs Ward, with vs without HS 71.
2. Final k-means (1000 random starts -> always the same best solution).
3. Attach the 11 MIRROR countries (bias-corrected at step 6) to the nearest group,
   flagged as indicative.

Writes data/processed/step09_k_selection.csv, step09_clusters.csv, step09_centroids.csv
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.metrics import adjusted_rand_score, silhouette_samples

from aer.clustering import assign, evaluate_k, kmeans, relabel_by_size, ward
from aer.config import DATA_PROCESSED

K = 3  # decided from the table below: see docs/journal.md (step 9)

dataset = pd.read_csv(DATA_PROCESSED / "step06_dataset.csv", index_col="iso3")
X_all = pd.read_csv(DATA_PROCESSED / "step08_features.csv", index_col="iso3")
X_alt = pd.read_csv(DATA_PROCESSED / "step08_features_noprecious.csv", index_col="iso3")
X_old = pd.read_csv(DATA_PROCESSED / "step08_features_zscore.csv", index_col="iso3")
direct = dataset.index[dataset["source"] == "direct"]
mirror = dataset.index[dataset["source"] == "mirror"]
X, Xa = X_all.loc[direct], X_alt.loc[direct]

# ---------- 1. how many groups? ----------
table = evaluate_k(X, X_alt=Xa)
table.round(3).to_csv(DATA_PROCESSED / "step09_k_selection.csv")
print("Choice of k (43 direct countries):")
print(table.round(3).to_string())

# ---------- 2. final model ----------
model = kmeans(X, K)
ordered, mapping = relabel_by_size(model.labels_)  # group 1 = biggest
labels = pd.Series(ordered, index=direct)
print(f"\nFinal k-means, k={K}: sizes {np.bincount(ordered).tolist()}, "
      f"inertia {model.inertia_:.2f}")
print(f"  agreement with Ward: {adjusted_rand_score(labels, ward(X, K)):.2f}")
without = kmeans(Xa, K).labels_
print(f"  agreement without HS 71: {adjusted_rand_score(labels, without):.2f}")
old = kmeans(X_old.loc[direct], K).labels_
print(f"  agreement with the former z-score method: {adjusted_rand_score(labels, old):.2f}")

# ---------- 3. attach mirror countries ----------
fitted = pd.DataFrame({"cluster": labels, "silhouette": silhouette_samples(X, labels)})
fitted["membership"] = "fitted"
attached = assign(model, X_all.loc[mirror]).assign(membership="attached (mirror data)")
attached["cluster"] = attached["cluster"].map(mapping)
UNCERTAIN = 0.25  # nearest centre less than 0.25 closer than the second one: borderline
attached["uncertain"] = attached["margin"] < UNCERTAIN
out = (dataset[["name_en", "name_ru", "name_fr", "source"]]
       .join(pd.concat([fitted, attached])))
out["cluster"] = out["cluster"].astype(int) + 1  # groups numbered 1..K
out.round(3).to_csv(DATA_PROCESSED / "step09_clusters.csv")

inverse = {new: old for old, new in mapping.items()}
centroids = pd.DataFrame([model.cluster_centers_[inverse[g]] for g in range(K)], columns=X.columns,
                         index=pd.Index(range(1, K + 1), name="cluster"))
centroids.round(3).to_csv(DATA_PROCESSED / "step09_centroids.csv")

# Readable profile: each group compared with the typical (average) country with direct data.
# For CLR columns, exp(difference) = "x times the typical share" (relative to the other families).
diff = centroids - X.mean()
profiles = diff.copy()
clr_cols = [c for c in X.columns if c.startswith("clr_")]
profiles[clr_cols] = np.exp(diff[clr_cols])
profiles = profiles.rename(columns=lambda c: c.replace("clr_", "x_"))
profiles.round(3).to_csv(DATA_PROCESSED / "step09_profiles.csv")

for g in range(1, K + 1):
    m = out[out["cluster"] == g]
    top = profiles.loc[g, [c for c in profiles if c.startswith("x_")]].sort_values(ascending=False)
    print(f"\nGroup {g} ({len(m)} countries): {', '.join(m['name_en'])}")
    print("  more than typical: " + ", ".join(f"{c[2:]} ×{v:.1f}" for c, v in top.head(4).items()))
    print("  less than typical: " + ", ".join(f"{c[2:]} ×{v:.1f}" for c, v in top.tail(3).items()))
    print(f"  richness (z): {profiles.loc[g, 'log_gdp_per_capita']:+.1f}, "
          f"size (z): {profiles.loc[g, 'log_population']:+.1f}")
print("\nMirror countries attached (margin = certainty):")
print(attached.assign(cluster=attached["cluster"] + 1).round(2).to_string())
