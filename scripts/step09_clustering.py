"""Step 9 — Group African countries by import structure.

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

from aer.clustering import assign, evaluate_k, kmeans, ward
from aer.config import DATA_PROCESSED

K = 3  # decided from the table below: see docs/journal.md (step 9)

dataset = pd.read_csv(DATA_PROCESSED / "step06_dataset.csv", index_col="iso3")
X_all = pd.read_csv(DATA_PROCESSED / "step08_features.csv", index_col="iso3")
X_alt = pd.read_csv(DATA_PROCESSED / "step08_features_noprecious.csv", index_col="iso3")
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
labels = pd.Series(model.labels_, index=direct)
print(f"\nFinal k-means, k={K}: sizes {np.bincount(model.labels_).tolist()}, "
      f"inertia {model.inertia_:.2f}")
print(f"  agreement with Ward: {adjusted_rand_score(labels, ward(X, K)):.2f}")
without = kmeans(Xa, K).labels_
print(f"  agreement without HS 71: {adjusted_rand_score(labels, without):.2f}")

# ---------- 3. attach mirror countries ----------
fitted = pd.DataFrame({"cluster": labels, "silhouette": silhouette_samples(X, labels)})
fitted["membership"] = "fitted"
attached = assign(model, X_all.loc[mirror]).assign(membership="attached (mirror data)")
UNCERTAIN = 0.25  # nearest centre less than 0.25 closer than the second one: borderline
attached["uncertain"] = attached["margin"] < UNCERTAIN
out = (dataset[["name_en", "name_ru", "name_fr", "source"]]
       .join(pd.concat([fitted, attached])))
out["cluster"] = out["cluster"].astype(int) + 1  # groups numbered 1..K
out.round(3).to_csv(DATA_PROCESSED / "step09_clusters.csv")

centroids = pd.DataFrame(model.cluster_centers_, columns=X.columns,
                         index=pd.Index(range(1, K + 1), name="cluster"))
centroids.round(3).to_csv(DATA_PROCESSED / "step09_centroids.csv")

for g in range(1, K + 1):
    m = out[out["cluster"] == g]
    top = centroids.loc[g].sort_values(ascending=False)
    print(f"\nGroup {g} ({len(m)} countries): {', '.join(m['name_en'])}")
    print(f"  above average: {', '.join(top.index[:4])}")
    print(f"  below average: {', '.join(top.index[-3:])}")
print("\nMirror countries attached (margin = certainty):")
print(attached.assign(cluster=attached["cluster"] + 1).round(2).to_string())
