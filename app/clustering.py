"""Clustering of African countries by import structure (НИРС).

Works the same on mock data and on the real UN Comtrade data.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import fcluster, linkage
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import davies_bouldin_score, silhouette_score
from sklearn.preprocessing import StandardScaler

ECON_COLS = ["gdp_per_capita", "population_m", "import_growth"]


@dataclass
class ClusterResult:
    labels: np.ndarray
    coords: np.ndarray  # PCA 2D
    explained: np.ndarray
    linkage: np.ndarray
    X: np.ndarray
    scores: pd.DataFrame  # quality by k


def feature_matrix(df: pd.DataFrame, product_cols: list[str]) -> np.ndarray:
    feats = df[product_cols].copy()
    feats["log_gdp_pc"] = np.log(df["gdp_per_capita"])
    feats["log_pop"] = np.log(df["population_m"])
    feats["import_growth"] = df["import_growth"]
    return StandardScaler().fit_transform(feats)


def run(df: pd.DataFrame, product_cols: list[str], k: int, method: str) -> ClusterResult:
    X = feature_matrix(df, product_cols)
    Z = linkage(X, method="ward")
    if method == "kmeans":
        labels = KMeans(n_clusters=k, n_init=20, random_state=0).fit_predict(X)
    else:
        labels = fcluster(Z, t=k, criterion="maxclust") - 1
    pca = PCA(n_components=2, random_state=0).fit(X)
    rows = []
    for kk in range(2, 9):
        lab = KMeans(n_clusters=kk, n_init=20, random_state=0).fit_predict(X)
        rows.append({"k": kk, "silhouette": silhouette_score(X, lab),
                     "davies_bouldin": davies_bouldin_score(X, lab)})
    return ClusterResult(_relabel_by_size(labels), pca.transform(X), pca.explained_variance_ratio_,
                         Z, X, pd.DataFrame(rows))


def _relabel_by_size(labels: np.ndarray) -> np.ndarray:
    """Group 1 = biggest group, so colors stay stable between runs."""
    order = pd.Series(labels).value_counts().index.tolist()
    mapping = {old: new for new, old in enumerate(order)}
    return np.array([mapping[x] for x in labels])


def cluster_profiles(df: pd.DataFrame, labels: np.ndarray, product_cols: list[str]) -> pd.DataFrame:
    """Average import share per product group, for each cluster."""
    return df[product_cols].groupby(labels).mean()


def product_fit(profiles: pd.DataFrame, rca: pd.DataFrame) -> pd.DataFrame:
    """Fit score = how much a group over-imports a product × how competitive Russia is on it.

    demand index = cluster share / average share across Africa (1 = average)
    fit = demand index × Russia's RCA, rescaled 0–100.
    """
    demand_index = profiles / profiles.mean(axis=0)
    r = rca.set_index("product")["russia_rca"].reindex(profiles.columns)
    raw = demand_index * r.values
    return (100 * raw / raw.to_numpy().max()).round(0)


def cluster_names(profiles: pd.DataFrame, product_names: dict[str, str]) -> list[str]:
    """Name each cluster after its two most over-imported product groups."""
    idx = profiles / profiles.mean(axis=0)
    names = []
    for _, row in idx.iterrows():
        top = row.sort_values(ascending=False).index[:2]
        names.append(" + ".join(product_names[p] for p in top))
    return names
