"""Step 12 — Prepare compact data files for the dashboard (data/dashboard/).

The dashboard shows the validated research results; it does not recompute anything heavy.
Files written:
- countries.csv   one row per country: group, data source, import shares, profile, Russia's share,
                  top 3 suppliers, position on the first two PCA axes
- groups.csv      one row per group: size, wealth, imports, suppliers, Russia's position
- profiles.csv    group × family: "how many times more than a typical African country"
- suppliers.csv   group × main supplier: share of imports
- families.csv    family names (en/ru) + Russia's world RCA and presence index in Africa
- fit.csv         group × family: fit score and its three parts, untapped potential
- k_selection.csv quality of the clustering for k = 2..8
"""

from __future__ import annotations

import pandas as pd
from sklearn.decomposition import PCA

from aer.config import DATA_PROCESSED as P, ROOT
from aer.products import family_names

OUT = ROOT / "data" / "dashboard"
OUT.mkdir(exist_ok=True)
YEARS = range(2019, 2024)
EU27 = {"AUT", "BEL", "BGR", "HRV", "CYP", "CZE", "DNK", "EST", "FIN", "FRA", "DEU", "GRC", "HUN",
        "IRL", "ITA", "LVA", "LTU", "LUX", "MLT", "NLD", "POL", "PRT", "ROU", "SVK", "SVN", "ESP",
        "SWE"}
PARTNER_RU = {"EU27": "ЕС", "CHN": "Китай", "IND": "Индия", "USA": "США", "ARE": "ОАЭ",
              "SAU": "Саудовская Аравия", "ZAF": "ЮАР", "TUR": "Турция", "RUS": "Россия",
              "GBR": "Великобритания", "JPN": "Япония", "KOR": "Республика Корея", "BRA": "Бразилия",
              "THA": "Таиланд", "MYS": "Малайзия", "IDN": "Индонезия", "CHE": "Швейцария",
              "SGP": "Сингапур", "CMR": "Камерун", "CIV": "Кот-д'Ивуар", "SEN": "Сенегал",
              "NGA": "Нигерия", "KEN": "Кения", "EGY": "Египет", "MAR": "Марокко", "TGO": "Того",
              "BEN": "Бенин", "GHA": "Гана", "TZA": "Танзания", "UGA": "Уганда", "ZMB": "Замбия",
              "NAM": "Намибия", "BWA": "Ботсвана", "MOZ": "Мозамбик", "ZWE": "Зимбабве",
              "COD": "ДР Конго", "ETH": "Эфиопия", "PAK": "Пакистан", "OMN": "Оман", "VNM": "Вьетнам",
              "CAN": "Канада", "AUS": "Австралия", "ARG": "Аргентина", "UKR": "Украина",
              "BFA": "Буркина-Фасо", "MLI": "Мали", "TUN": "Тунис", "DZA": "Алжир", "LBY": "Ливия"}
PARTNER_EN = {"EU27": "European Union", "ARE": "UAE", "USA": "USA", "GBR": "United Kingdom",
              "KOR": "South Korea", "COD": "DR Congo"}

data = pd.read_csv(P / "step06_dataset.csv", index_col="iso3")
cl = pd.read_csv(P / "step09_clusters.csv", index_col="iso3")
X = pd.read_csv(P / "step08_features.csv", index_col="iso3")
shares = [c for c in data if c.startswith("share_")]

# --- countries ---
c = data[["name_en", "name_ru", "source", "imports_bn_usd", "gdp_per_capita", "population"] + shares].copy()
c["population_m"] = c.pop("population") / 1e6
c = c.join(cl[["cluster", "membership", "uncertain", "silhouette", "margin"]])

fitted = cl.index[cl["membership"] == "fitted"]
pca = PCA(2).fit(X.loc[fitted])
c[["pc1", "pc2"]] = pca.transform(X.loc[c.index])

imp = pd.read_csv(P / "step03_imports_direct.csv")
imp = imp[imp["period"].isin(YEARS)]
panel = imp[["iso3", "period"]].drop_duplicates()
ru = pd.read_csv(P / "step04_russia_to_africa.csv").merge(panel, on=["iso3", "period"])
c["russia_share"] = ru.groupby("iso3")["value"].sum() / imp.groupby("iso3")["primaryValue"].sum()

sup = pd.read_csv(P / "step07_suppliers.csv")
sup["supplier"] = sup["partnerISO"].where(~sup["partnerISO"].isin(EU27), "EU27")
desc = sup.drop_duplicates("partnerISO").set_index("partnerISO")["partnerDesc"]
s = sup.groupby(["iso3", "supplier"])["value"].sum()
s = (s / s.groupby(level=0).transform("sum")).rename("share").reset_index()
s = s.sort_values(["iso3", "share"], ascending=[True, False]).groupby("iso3").head(3)
for lang in ["en", "ru"]:
    names = PARTNER_EN if lang == "en" else PARTNER_RU
    label = s["supplier"].map(lambda p: names.get(p, desc.get(p, p)))
    c[f"top_suppliers_{lang}"] = (label + " " + (s["share"] * 100).round(0).astype(int).astype(str) + "%") \
        .groupby(s["iso3"]).agg(" · ".join)
c.index.name = "iso3"
c.round(5).to_csv(OUT / "countries.csv")

# --- groups, profiles, suppliers ---
g = pd.read_csv(P / "step10_groups.csv", index_col="cluster").drop(columns=["name_fr"])
g.to_csv(OUT / "groups.csv")
prof = pd.read_csv(P / "step09_profiles.csv", index_col="cluster").filter(like="x_")
prof.columns = [col[2:] for col in prof.columns]
prof.round(3).to_csv(OUT / "profiles.csv")
pd.read_csv(P / "step10_group_suppliers.csv").assign(
    name_en=lambda d: d.supplier.map(lambda p: PARTNER_EN.get(p, desc.get(p, p))),
    name_ru=lambda d: d.supplier.map(lambda p: PARTNER_RU.get(p, p)),
).to_csv(OUT / "suppliers.csv", index=False)

# --- Russia: families, fit score ---
rca = pd.read_csv(P / "step11a_rca_world.csv", index_col="family")
af = pd.read_csv(P / "step11b_rca_africa.csv", index_col="family")
fam = pd.DataFrame({"name_en": family_names("en"), "name_ru": family_names("ru")})
fam = fam.join(rca[["rca", "russia_exports_bn_usd", "russia_share_world_market"] +
                   [col for col in rca if col.startswith("rca_20")]])
fam = fam.join(af[["russia_sales_bn_usd", "imports_bn_usd", "russia_market_share", "presence_index",
                   "untapped_bn_usd"]])
fam.index.name = "family"
fam.round(4).to_csv(OUT / "families.csv")
fit = pd.read_csv(P / "step11c_fit_scores.csv").drop(columns=["name_en", "name_ru"])
fit.round(4).to_csv(OUT / "fit.csv", index=False)
pd.read_csv(P / "step09_k_selection.csv").to_csv(OUT / "k_selection.csv", index=False)

print(f"Written to {OUT.relative_to(ROOT)}:", sorted(p.name for p in OUT.glob("*.csv")))
print(f"PCA axes: {pca.explained_variance_ratio_.round(3)}")
print(c[["name_en", "cluster", "russia_share", "top_suppliers_en"]].head(5).to_string())
