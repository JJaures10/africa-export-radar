"""Step 2 — our first question to UN Comtrade:
"What did Benin import from the whole world, by product chapter (HS2)?"

Tries the most recent year first, then goes back until Benin has data.
Writes data/processed/step02_benin_imports.csv
"""

from __future__ import annotations

from aer.comtrade import KEEP, get_trade
from aer.config import DATA_PROCESSED

BENIN = 204  # UN M49 code

for year in (2024, 2023, 2022, 2021):
    df = get_trade(reporter=BENIN, period=year, flow="M", partner=0, cmd="AG2")
    print(f"{year}: {len(df)} rows")
    if not df.empty:
        break

if df.empty:
    raise SystemExit("No data for Benin in 2021–2024")

df = df.sort_values("primaryValue", ascending=False)
DATA_PROCESSED.mkdir(parents=True, exist_ok=True)
out = DATA_PROCESSED / "step02_benin_imports.csv"
df.to_csv(out, index=False)

total = df["primaryValue"].sum()
print(f"\nYear used: {year} — {len(df)} product chapters — total imports: {total / 1e9:.2f} bn USD")
print("\nColumns:")
for col in df.columns:
    print(f"  {col:<14} {KEEP[col]}")
print("\nTop 10 chapters:")
top = df.head(10).assign(share=lambda d: d["primaryValue"] / total)
for r in top.itertuples():
    print(f"  HS {r.cmdCode:>2}  {r.share:6.1%}  {r.primaryValue / 1e6:9.1f} M$  {r.cmdDesc[:60]}")
print(f"\nSaved to {out}")
