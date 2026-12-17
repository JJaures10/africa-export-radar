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
6. Mirror data is BIASED (it under-states fuels, over-states textiles...). Mirror shares are
   corrected family by family with the median ratio direct/mirror measured on the control
   countries that have both sources (Libya excluded: its "direct" figures equal the mirror,
   i.e. they are UN estimates). Factors saved in step06_mirror_calibration.csv.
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
def family_shares(df: pd.DataFrame) -> pd.DataFrame:
    df = df[~df["cmdCode"].isin(EXCLUDE)].assign(family=lambda x: x["cmdCode"].map(CHAPTER_TO_FAMILY))
    assert df["family"].notna().all(), "unknown HS chapter"
    v = (df.groupby(["iso3", "family"])["value"].sum().unstack(fill_value=0)
         .reindex(columns=FAMILY_IDS, fill_value=0))
    return v.div(v.sum(axis=1), axis=0)


imports = imports[~imports["cmdCode"].isin(EXCLUDE)]
n_years = imports.groupby("iso3")["period"].nunique()
total = imports.groupby("iso3")["value"].sum() / n_years   # average imports per year
shares = family_shares(imports)

# ---------- 3b. correct the bias of mirror data ----------
CONTROL_EXCLUDED = {"LBY"}  # its "direct" data are UN estimates identical to the mirror
controls = sorted((set(mirror["iso3"]) & set(direct["iso3"])) - CONTROL_EXCLUDED)
ratios = {}
for iso in controls:
    d_, m_ = direct[direct["iso3"] == iso], mirror[mirror["iso3"] == iso]
    years = set(d_["period"]) & set(m_["period"])         # compare the same years only
    ratios[iso] = (family_shares(d_[d_["period"].isin(years)]).loc[iso]
                   / family_shares(m_[m_["period"].isin(years)]).loc[iso])
ratios = pd.DataFrame(ratios)
factor = ratios.median(axis=1)
ratios.assign(factor=factor).round(3).to_csv(DATA_PROCESSED / f"step06_mirror_calibration{SUFFIX}.csv")
corrected = shares.loc[use_mirror] * factor
shares.loc[use_mirror] = corrected.div(corrected.sum(axis=1), axis=0)
shares = shares.add_prefix("share_")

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
