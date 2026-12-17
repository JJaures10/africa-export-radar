"""Step 11a — Russia's revealed comparative advantage (RCA) in world trade, by product family.

RCA (Balassa) = share of the family in Russia's exports / share of the family in world exports.
RCA > 1: Russia is specialised (competitive) in this family.

Data (collected at step 4, 2019–2023):
- Russia's exports: MIRROR data (what partner countries declare importing from Russia),
  because Russia has not published detailed trade data since 2022.
- World exports: declared by every reporting country. Russia reported up to 2021 but not
  in 2022–2023, so its mirror exports are added to the world total for those years.

Output: data/processed/step11a_rca_world.csv (one row per family).
"""

from __future__ import annotations

import pandas as pd

from aer.config import DATA_PROCESSED
from aer.products import CHAPTER_TO_FAMILY, family_names

RUSSIA_NOT_REPORTING = [2022, 2023]


def by_family(df: pd.DataFrame) -> pd.DataFrame:
    """Chapters -> 15 families, one column per year (US $)."""
    df = df.assign(family=df["cmdCode"].map(CHAPTER_TO_FAMILY)).dropna(subset=["family"])
    return df.pivot_table(index="family", columns="period", values="value", aggfunc="sum")


russia = by_family(pd.read_csv(DATA_PROCESSED / "step04_russia_to_world.csv"))
world = by_family(pd.read_csv(DATA_PROCESSED / "step04_world_exports.csv"))
world[RUSSIA_NOT_REPORTING] += russia[RUSSIA_NOT_REPORTING]


def rca(ru: pd.DataFrame | pd.Series, wo: pd.DataFrame | pd.Series):
    return (ru / ru.sum()) / (wo / wo.sum())


yearly = rca(russia, world)                              # one RCA per year
total = rca(russia.sum(axis=1), world.sum(axis=1))       # whole period 2019–2023

out = pd.DataFrame({
    "name_en": family_names("en"),
    "name_ru": family_names("ru"),
    "russia_exports_bn_usd": russia.mean(axis=1) / 1e9,        # average per year
    "share_russia_exports": russia.sum(axis=1) / russia.sum().sum(),
    "share_world_exports": world.sum(axis=1) / world.sum().sum(),
    "rca": total,
    **{f"rca_{y}": yearly[y] for y in yearly.columns},
    "russia_share_world_market": russia.sum(axis=1) / world.sum(axis=1),
}).sort_values("rca", ascending=False)
out.index.name = "family"

out.to_csv(DATA_PROCESSED / "step11a_rca_world.csv")
print(out[["name_en", "russia_exports_bn_usd", "rca", "rca_2019", "rca_2023"]].round(2).to_string())
print(f"\nFamilies with RCA > 1: {(out.rca > 1).sum()} of {len(out)}")
