"""Step 6 — Clean and assemble ONE table: 54 countries × (import shares + economic profile).

No API call: uses the files of steps 3, 4 and 5.

Decisions (see docs/journal.md):
1. Period 2019–2023, averaged over the years available.
2. Source: direct declarations if the country declared at least 3 of the 5 years,
   otherwise mirror data (what partners declare exporting to it).
3. 96 HS chapters -> 15 product families; shares of each family in total imports.
   HS 71 (precious stones and metals) can be excluded with EXCLUDE_PRECIOUS (aer/products.py).
4. Imports as % of GDP recomputed for every country from Comtrade (goods only),
   so the indicator is defined the same way everywhere and has no gaps.
5. GDP per capita and growth missing for 2 countries (Eritrea, South Sudan): filled with
   the median of their neighbouring countries, and flagged. (A first try with the countries
   whose import STRUCTURE is the most similar gave Eritrea an implausible ≈ 2,100 $/inhabitant:
   import structure says little about income level.)

Writes data/processed/step06_dataset.csv
"""

from __future__ import annotations

import sys

import numpy as np
import pandas as pd

from aer.config import DATA_PROCESSED
from aer.countries import africa_table
from aer.products import CHAPTER_TO_FAMILY, EXCLUDED_CHAPTERS, FAMILY_IDS

YEARS = range(2019, 2024)
# `--exclude-precious`: build a second version without HS 71 (precious stones and metals)
EXCLUDE = {71} if "--exclude-precious" in sys.argv else set(EXCLUDED_CHAPTERS)
SUFFIX = "_noprecious" if EXCLUDE else ""
MIN_DIRECT_YEARS = 3

africa = africa_table().set_index("iso3")

# ---------- 1. load both sources in the same shape: iso3, period, chapter, value ----------
direct = pd.read_csv(DATA_PROCESSED / "step03_imports_direct.csv")
direct = direct.rename(columns={"primaryValue": "value"})[["iso3", "period", "cmdCode", "value"]]
mirror = pd.read_csv(DATA_PROCESSED / "step04_mirror_imports.csv")[
    ["iso3", "period", "cmdCode", "value"]]
for df in (direct, mirror):
    df["period"] = df["period"].astype(int)
    df["cmdCode"] = df["cmdCode"].astype(int)
direct = direct[direct["period"].isin(YEARS)]
mirror = mirror[mirror["period"].isin(YEARS)]

# ---------- 2. choose the source of each country ----------
n_direct = direct.groupby("iso3")["period"].nunique().reindex(africa.index, fill_value=0)
use_direct = n_direct[n_direct >= MIN_DIRECT_YEARS].index
use_mirror = n_direct[n_direct < MIN_DIRECT_YEARS].index
imports = pd.concat([direct[direct["iso3"].isin(use_direct)].assign(source="direct"),
                     mirror[mirror["iso3"].isin(use_mirror)].assign(source="mirror")])
missing = set(africa.index) - set(imports["iso3"])
assert not missing, f"no import data at all for {missing}"

# ---------- 3. average over the years, group chapters into families, compute shares ----------
imports = imports[~imports["cmdCode"].isin(EXCLUDE)]
imports["family"] = imports["cmdCode"].map(CHAPTER_TO_FAMILY)
assert imports["family"].notna().all(), "unknown HS chapter"
n_years = imports.groupby("iso3")["period"].nunique()
by_family = (imports.groupby(["iso3", "family"])["value"].sum()
             .unstack(fill_value=0).reindex(columns=FAMILY_IDS, fill_value=0))
by_family = by_family.div(n_years, axis=0)              # average per year
total = by_family.sum(axis=1)
shares = by_family.div(total, axis=0).add_prefix("share_")

# ---------- 4. economic profile ----------
wdi = pd.read_csv(DATA_PROCESSED / "step05_wdi.csv", index_col="iso3")
eco = wdi[["gdp_per_capita", "population", "gdp_growth"]].copy()

# ---------- 5. fill GDP gaps with the median of neighbouring countries ----------
NEIGHBOURS = {
    "ERI": ["ETH", "SDN", "DJI"],                       # land borders
    "SSD": ["SDN", "ETH", "KEN", "UGA", "COD", "CAF"],  # land borders
}
eco["gdp_imputed"] = eco["gdp_per_capita"].isna()
for iso in eco.index[eco["gdp_imputed"]]:
    peers = NEIGHBOURS[iso]
    for col in ("gdp_per_capita", "gdp_growth"):
        eco.loc[iso, col] = eco.loc[peers, col].median()

gdp_usd = eco["gdp_per_capita"] * eco["population"]
eco["imports_goods_pct_gdp"] = 100 * total / gdp_usd

# ---------- 6. assemble and check ----------
dataset = (africa[["m49", "name_en", "name_ru", "name_fr"]]
           .join(pd.DataFrame({"source": imports.groupby("iso3")["source"].first(),
                               "years_used": n_years,
                               "imports_bn_usd": total / 1e9}))
           .join(shares).join(eco))

share_cols = [c for c in dataset.columns if c.startswith("share_")]
assert len(dataset) == 54
assert np.allclose(dataset[share_cols].sum(axis=1), 1.0), "shares must add up to 1"
assert dataset.drop(columns=["name_ru", "name_fr"]).notna().all().all(), "missing values left"

dataset.round(6).to_csv(DATA_PROCESSED / f"step06_dataset{SUFFIX}.csv")

print(f"Version: {'without HS 71' if EXCLUDE else 'all chapters'}")
print(f"Dataset: {dataset.shape[0]} countries × {dataset.shape[1]} columns")
print(f"Source: {(dataset.source == 'direct').sum()} direct, "
      f"{(dataset.source == 'mirror').sum()} mirror -> {sorted(use_mirror)}")
print(f"GDP imputed for: {dataset.index[dataset.gdp_imputed].tolist()}")
print("\nAverage share of each family across the 54 countries:")
print((dataset[share_cols].mean().sort_values(ascending=False) * 100).round(1).to_string())
