"""Step 3 — Imports of the 54 African countries, by HS2 chapter, 2019–2024.

One request per country (all years at once): 54 requests in total.
Data DECLARED BY EACH COUNTRY itself ("direct" data). Countries that did not
declare a year will show up as gaps in the coverage table — handled in a later step.

Writes:
  data/processed/step03_imports_direct.csv   one row per country × year × chapter
  data/processed/step03_coverage.csv         one row per country × year: declared or not
"""

from __future__ import annotations

import time

import pandas as pd

from aer.comtrade import ComtradeError, get_trade
from aer.config import DATA_PROCESSED
from aer.countries import africa_table

YEARS = [2019, 2020, 2021, 2022, 2023, 2024]
PAUSE_S = 1.5  # be polite with the free API

countries = africa_table()
frames, failures = [], []


def fetch(c) -> pd.DataFrame | None:
    try:
        df = get_trade(reporter=c.m49, period=",".join(map(str, YEARS)), flow="M",
                       partner=0, cmd="AG2")
    except ComtradeError as e:
        print(f"    {c.iso3} {c.name_en:<22} ERROR {e}")
        return None
    years = sorted(df["period"].unique()) if not df.empty else []
    print(f"    {c.iso3} {c.name_en:<22} {len(df):4} rows  years: {years}")
    return df.assign(iso3=c.iso3) if not df.empty else df


todo = list(countries.itertuples())
for round_ in (1, 2):  # second round = retry the countries that failed
    if not todo:
        break
    print(f"Round {round_}: {len(todo)} countries")
    failed = []
    for c in todo:
        df = fetch(c)
        if df is None:
            failed.append(c)
        elif not df.empty:
            frames.append(df)
        time.sleep(PAUSE_S)
    todo = failed
failures = [c.iso3 for c in todo]

data = pd.concat(frames, ignore_index=True)
data["period"] = data["period"].astype(int)

# Sanity check: the ISO code Comtrade returns must match the one we asked for
mismatch = data[data["reporterISO"] != data["iso3"]]
if not mismatch.empty:
    print("\n⚠️ Code mismatches:", mismatch[["iso3", "reporterISO"]].drop_duplicates().values.tolist())

DATA_PROCESSED.mkdir(parents=True, exist_ok=True)
data.to_csv(DATA_PROCESSED / "step03_imports_direct.csv", index=False)

# Coverage: which country declared which year, and the total imports it declared
totals = data.groupby(["iso3", "period"])["primaryValue"].sum().unstack()
coverage = countries.set_index("iso3")[["name_en"]].join(totals)
coverage.columns = ["name_en"] + [str(y) for y in coverage.columns[1:]]
for y in map(str, YEARS):
    if y not in coverage:
        coverage[y] = float("nan")
coverage["years_declared"] = coverage[[str(y) for y in YEARS]].notna().sum(axis=1)
coverage.to_csv(DATA_PROCESSED / "step03_coverage.csv")

print(f"\nRows: {len(data):,} — countries with data: {data['iso3'].nunique()}/54 — errors: {failures}")
print("\nCountries declaring each year:")
for y in map(str, YEARS):
    print(f"  {y}: {coverage[y].notna().sum():2}/54")
print("\nCountries with no data at all:",
      coverage.index[coverage["years_declared"] == 0].tolist())
