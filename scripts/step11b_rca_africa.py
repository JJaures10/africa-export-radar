"""Step 11b — Russia's position in African markets, by product family (bilateral RCA).

For each family k (2019–2023, African countries that declare their imports):
- Russia's market share in Africa      = imports from Russia / total imports
- bilateral RCA (Russia → Africa)      = share of k in Russia's sales to Africa
                                         / share of k in Africa's imports
- presence index                       = Russia's market share in Africa
                                         / Russia's share of world exports (step 11a)
  < 1: Russia sells LESS in Africa than its world weight would suggest.
- untapped potential (bn $/yr)         = extra sales if Russia had, in Africa, its world share.

The same is computed for each group of countries (step 9).

Outputs: data/processed/step11b_rca_africa.csv (Africa) and step11b_rca_groups.csv (group × family).
"""

from __future__ import annotations

import pandas as pd

from aer.config import DATA_PROCESSED
from aer.products import CHAPTER_TO_FAMILY, family_names

YEARS = range(2019, 2024)
P = DATA_PROCESSED

imports = pd.read_csv(P / "step03_imports_direct.csv")
russia = pd.read_csv(P / "step04_russia_to_africa.csv")
world = pd.read_csv(P / "step11a_rca_world.csv", index_col="family")
groups = pd.read_csv(P / "step09_clusters.csv", index_col="iso3")["cluster"]

# Same panel for numerator and denominator: country-years that declared their imports
imports = imports[imports["period"].isin(YEARS)].rename(columns={"primaryValue": "value"})
panel = imports[["iso3", "period"]].drop_duplicates()
russia = russia.merge(panel, on=["iso3", "period"])


def by_family(df: pd.DataFrame, keys: list[str]) -> pd.Series:
    df = df.assign(family=df["cmdCode"].map(CHAPTER_TO_FAMILY)).dropna(subset=["family"])
    return df.groupby(keys + ["family"])["value"].sum() / len(YEARS)  # average per year


def indicators(ru: pd.Series, im: pd.Series) -> pd.DataFrame:
    ru = ru.reindex(im.index, fill_value=0)
    out = pd.DataFrame({
        "russia_sales_bn_usd": ru / 1e9,
        "imports_bn_usd": im / 1e9,
        "russia_market_share": ru / im,
        "rca_africa": (ru / ru.sum()) / (im / im.sum()),
    })
    out["rca_world"] = world["rca"]
    out["russia_share_world_market"] = world["russia_share_world_market"]
    out["presence_index"] = out["russia_market_share"] / out["russia_share_world_market"]
    gap = (out["russia_share_world_market"] - out["russia_market_share"]) * out["imports_bn_usd"]
    out["untapped_bn_usd"] = gap.clip(lower=0)
    out.insert(0, "name_en", out.index.map(family_names("en")))
    out.insert(1, "name_ru", out.index.map(family_names("ru")))
    return out


# --- Africa as a whole ---
africa = indicators(by_family(russia, []), by_family(imports, []))
africa = africa.sort_values("rca_world", ascending=False)
africa.to_csv(P / "step11b_rca_africa.csv")

# --- Each group of countries ---
imports["cluster"] = imports["iso3"].map(groups)
russia["cluster"] = russia["iso3"].map(groups)
im_g, ru_g = by_family(imports, ["cluster"]), by_family(russia, ["cluster"])
rows = []
for g in sorted(imports["cluster"].unique()):
    t = indicators(ru_g.xs(g, level="cluster") if g in ru_g.index.get_level_values(0) else pd.Series(dtype=float),
                   im_g.xs(g, level="cluster"))
    rows.append(t.assign(cluster=g, n_countries=imports.loc[imports.cluster == g, "iso3"].nunique()))
by_group = pd.concat(rows).reset_index().set_index(["cluster", "family"])
by_group.to_csv(P / "step11b_rca_groups.csv")

cols = ["name_en", "russia_sales_bn_usd", "russia_market_share", "russia_share_world_market",
        "presence_index", "rca_africa", "untapped_bn_usd"]
print(africa[cols].round(3).to_string())
print(f"\nCountries covered: {imports.iso3.nunique()} "
      f"| Russia's overall share in Africa: {africa.russia_sales_bn_usd.sum() / africa.imports_bn_usd.sum():.1%}")
