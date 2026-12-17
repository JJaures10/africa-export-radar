"""Step 11c — Fit score: which Russian products for which group of African countries?

For each group g × product family k, three questions, each scored from 0 to 1:
1. NEED   — does the group import this family more than a typical African country?
            ratio x (step 9): x = 0.5 -> 0, x = 1 -> 0.5, x = 2 -> 1   [(log2 x + 1) / 2]
2. STRENGTH — is Russia competitive in world trade? world RCA (step 11a):
            RCA = 1 -> 0, RCA = 8 -> 1                                   [log RCA / log 8]
3. ROOM   — is Russia under-represented in this market? presence index p (step 11b):
            p >= 1 -> 0, p = 0 -> 1                                      [1 - p]

Fit score = geometric mean of the three (0 if any is 0: a product needs all three).
The size of the prize (untapped bn $/yr, step 11b) is reported next to it, not mixed in.

Robustness: ranking compared with an arithmetic mean of the three scores.

Output: data/processed/step11c_fit_scores.csv
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from aer.config import DATA_PROCESSED as P

profiles = pd.read_csv(P / "step09_profiles.csv", index_col="cluster")
groups = pd.read_csv(P / "step11b_rca_groups.csv", index_col=["cluster", "family"])

x = profiles.filter(like="x_").rename(columns=lambda c: c[2:]).stack()
x.index.names = ["cluster", "family"]

df = groups.join(x.rename("need_ratio"))
df["need"] = ((np.log2(df["need_ratio"]) + 1) / 2).clip(0, 1)
df["strength"] = (np.log(df["rca_world"]) / np.log(8)).clip(0, 1)
df["room"] = (1 - df["presence_index"]).clip(0, 1)
parts = df[["need", "strength", "room"]]
df["fit_score"] = parts.prod(axis=1) ** (1 / 3)
df["fit_score_arith"] = parts.mean(axis=1).where(parts.min(axis=1) > 0, 0)
df["rank_in_group"] = df.groupby(level=0)["fit_score"].rank(ascending=False, method="first").astype(int)

cols = ["name_en", "name_ru", "need_ratio", "rca_world", "presence_index", "need", "strength", "room",
        "fit_score", "fit_score_arith", "rank_in_group", "russia_sales_bn_usd", "imports_bn_usd",
        "untapped_bn_usd"]
df = df[cols].sort_values(["cluster", "fit_score"], ascending=[True, False])
df.to_csv(P / "step11c_fit_scores.csv")

for g, t in df.groupby(level=0):
    t = t[t.fit_score > 0]
    print(f"\nGROUP {g}")
    print(t[["name_en", "need_ratio", "rca_world", "presence_index", "fit_score", "untapped_bn_usd"]]
          .round(2).droplevel(0).to_string())

same = df.groupby(level=0).apply(
    lambda t: set(t.nlargest(3, "fit_score").index) == set(t.nlargest(3, "fit_score_arith").index))
print("\nSame top 3 with the arithmetic mean:", same.to_dict())
