"""Clustering of African countries by import structure (НИРС), and its quality checks."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.cluster import AgglomerativeClustering, KMeans
from sklearn.metrics import (
    adjusted_rand_score,
    calinski_harabasz_score,
    davies_bouldin_score,
    silhouette_score,
)

N_INIT = 1000  # many random starts: k-means then always finds the same (best) solution
SEED = 0


def kmeans(X: pd.DataFrame, k: int, n_init: int = N_INIT, seed: int = SEED) -> KMeans:
    return KMeans(n_clusters=k, n_init=n_init, random_state=seed).fit(X)


def ward(X: pd.DataFrame, k: int) -> np.ndarray:
    return AgglomerativeClustering(n_clusters=k, linkage="ward").fit_predict(X)


def stability(X: pd.DataFrame, k: int, n_boot: int = 100, frac: float = 0.8,
              seed: int = SEED) -> float:
    """Remove 20 % of the countries at random, cluster again, compare with the full solution
    on the remaining countries (adjusted Rand index: 1 = same groups, 0 = random). Average."""
    rng = np.random.default_rng(seed)
    full = kmeans(X, k, n_init=50).labels_
    scores = []
    for b in range(n_boot):
        idx = rng.choice(len(X), int(frac * len(X)), replace=False)
        sub = KMeans(n_clusters=k, n_init=20, random_state=b).fit_predict(X.iloc[idx])
        scores.append(adjusted_rand_score(full[idx], sub))
    return float(np.mean(scores))


def evaluate_k(X: pd.DataFrame, ks=range(2, 9), X_alt: pd.DataFrame | None = None) -> pd.DataFrame:
    rows = []
    for k in ks:
        km = kmeans(X, k, n_init=100)
        w = ward(X, k)
        row = {
            "k": k,
            "inertia": km.inertia_,                                   # elbow method
            "silhouette": silhouette_score(X, km.labels_),           # higher = better separated
            "davies_bouldin": davies_bouldin_score(X, km.labels_),   # lower = better
            "calinski_harabasz": calinski_harabasz_score(X, km.labels_),  # higher = better
            "stability": stability(X, k),
            "agreement_kmeans_ward": adjusted_rand_score(km.labels_, w),
            "smallest_group": int(np.bincount(km.labels_).min()),
        }
        if X_alt is not None:
            row["agreement_without_hs71"] = adjusted_rand_score(
                km.labels_, kmeans(X_alt, k, n_init=100).labels_)
        rows.append(row)
    return pd.DataFrame(rows).set_index("k")


def relabel_by_size(labels: np.ndarray) -> tuple[np.ndarray, dict[int, int]]:
    """Number groups 0..k-1 from the biggest to the smallest, so the numbering is stable."""
    order = pd.Series(labels).value_counts().index.tolist()
    mapping = {old: new for new, old in enumerate(order)}
    return np.array([mapping[x] for x in labels]), mapping


def assign(model: KMeans, X_new: pd.DataFrame) -> pd.DataFrame:
    """Attach new countries to the nearest group centre; `margin` = how much closer that centre
    is than the second nearest (small margin = uncertain assignment)."""
    d = model.transform(X_new)
    order = np.sort(d, axis=1)
    return pd.DataFrame({"cluster": d.argmin(axis=1), "distance": order[:, 0],
                         "margin": order[:, 1] - order[:, 0]}, index=X_new.index)
