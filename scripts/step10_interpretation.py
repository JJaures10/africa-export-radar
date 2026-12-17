"""Step 10 — Describe each group: size, wealth, what it imports, who supplies it,
where Russia stands today, and which members are borderline.

No API call. Writes:
  data/processed/step10_groups.csv            one row per group (key figures + names)
  data/processed/step10_group_suppliers.csv   group × main supplier (share of imports)
  data/processed/step10_borderline.csv        borderline members (low silhouette / uncertain)
"""

from __future__ import annotations

import pandas as pd

from aer.config import DATA_PROCESSED as P
from aer.groups import GROUPS

EU27 = {"AUT", "BEL", "BGR", "HRV", "CYP", "CZE", "DNK", "EST", "FIN", "FRA", "DEU", "GRC", "HUN",
        "IRL", "ITA", "LVA", "LTU", "LUX", "MLT", "NLD", "POL", "PRT", "ROU", "SVK", "SVN", "ESP",
        "SWE"}
MAIN_SUPPLIERS = ["EU27", "CHN", "IND", "USA", "ARE", "SAU", "ZAF", "TUR", "RUS"]
BORDERLINE_SILHOUETTE = 0.10

cl = pd.read_csv(P / "step09_clusters.csv", index_col="iso3")
data = pd.read_csv(P / "step06_dataset.csv", index_col="iso3")
prof = pd.read_csv(P / "step09_profiles.csv", index_col="cluster")
sup = pd.read_csv(P / "step07_suppliers.csv")
ru = pd.read_csv(P / "step04_russia_to_africa.csv")
ru = ru[ru["period"].between(2019, 2023)]
ru_avg = ru.groupby("iso3")["value"].sum() / ru.groupby("iso3")["period"].nunique()
sup["supplier"] = sup["partnerISO"].where(~sup["partnerISO"].isin(EU27), "EU27")

rows, sup_rows = [], []
for g, names in GROUPS.items():
    members = cl.index[cl["cluster"] == g]
    x = data.loc[members]
    s = sup[sup["iso3"].isin(members)].groupby("supplier")["value"].sum()
    s = s / s.sum()
    ranking = list(s.sort_values(ascending=False).index)
    ru_exports = ru_avg.reindex(members).fillna(0).sum()
    top_x = prof.loc[g, [c for c in prof if c.startswith("x_")]].sort_values(ascending=False)
    rows.append({
        "cluster": g, "name_fr": names["fr"], "name_ru": names["ru"], "name_en": names["en"],
        "n_countries": len(members),
        "n_fitted": int((cl.loc[members, "membership"] == "fitted").sum()),
        "imports_bn_usd": x["imports_bn_usd"].sum(),
        "population_m": x["population"].sum() / 1e6,
        "gdp_per_capita_median": x["gdp_per_capita"].median(),
        "most_distinctive": ", ".join(f"{c[2:]} ×{v:.1f}" for c, v in top_x.head(3).items()),
        "least_distinctive": ", ".join(f"{c[2:]} ×{v:.1f}" for c, v in top_x.tail(2).items()),
        "first_supplier": ranking[0], "first_supplier_share": s[ranking[0]],
        "russia_exports_bn_usd": ru_exports / 1e9,
        "russia_market_share": ru_exports / (x["imports_bn_usd"].sum() * 1e9),
        "russia_supplier_rank": ranking.index("RUS") + 1 if "RUS" in ranking else None,
    })
    for sp in MAIN_SUPPLIERS:
        sup_rows.append({"cluster": g, "supplier": sp, "share": s.get(sp, 0.0)})

groups = pd.DataFrame(rows).set_index("cluster")
groups.round(4).to_csv(P / "step10_groups.csv")
pd.DataFrame(sup_rows).round(4).to_csv(P / "step10_group_suppliers.csv", index=False)

border = cl[((cl["membership"] == "fitted") & (cl["silhouette"] < BORDERLINE_SILHOUETTE))
            | (cl["uncertain"] == True)]  # noqa: E712
border = border[["name_en", "name_ru", "cluster", "membership", "silhouette", "margin"]]
border.round(2).to_csv(P / "step10_borderline.csv")

pd.set_option("display.width", 200)
print(groups[["name_fr", "n_countries", "imports_bn_usd", "population_m", "gdp_per_capita_median",
              "first_supplier", "russia_market_share", "russia_supplier_rank"]].round(3).to_string())
print("\nBorderline members:")
print(border.round(2).to_string())
