"""Step 7b — Where do African countries buy from? Imports by SUPPLIER country, 2019–2023.

One request per year: all African reporters × every partner, total of all products.
Data declared by the African importers themselves (direct data).

Writes data/processed/step07_suppliers.csv: iso3, period, partnerISO, partnerDesc, value
"""

from __future__ import annotations

import time

import pandas as pd

from aer.comtrade import ComtradeError, get_trade
from aer.config import DATA_PROCESSED
from aer.countries import africa_table

YEARS = [2019, 2020, 2021, 2022, 2023]

africa = africa_table()
m49_to_iso = dict(zip(africa["m49"], africa["iso3"]))
reporters = ",".join(str(m) for m in africa["m49"])

parts = []
for y in YEARS:
    try:
        df = get_trade(reporter=reporters, period=y, flow="M", partner=None, cmd="TOTAL")
    except ComtradeError as e:
        print(f"{y}: ERROR {e}")
        continue
    df = df[df["partnerCode"] != 0]  # drop the "World" total row
    print(f"{y}: {len(df):,} rows, {df['reporterCode'].nunique()} reporters, "
          f"{df['partnerCode'].nunique()} partners")
    parts.append(df)
    time.sleep(2)

data = pd.concat(parts, ignore_index=True)
data = data.assign(iso3=data["reporterCode"].map(m49_to_iso),
                   period=data["period"].astype(int))
out = data[["iso3", "period", "partnerISO", "partnerDesc", "primaryValue"]].rename(
    columns={"primaryValue": "value"})
out.to_csv(DATA_PROCESSED / "step07_suppliers.csv", index=False)

top = (out.groupby("partnerDesc")["value"].sum() / out["value"].sum()).sort_values(
    ascending=False)
print("\nTop 12 suppliers of Africa (share of declared imports, 2019–2023):")
print((top.head(12) * 100).round(1).to_string())
print(f"\nRussia: rank {list(top.index).index('Russian Federation') + 1}, "
      f"{top['Russian Federation']:.1%}")
