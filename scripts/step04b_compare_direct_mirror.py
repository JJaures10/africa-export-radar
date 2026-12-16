"""Step 4b — How reliable is mirror data? Compare it with direct declarations.

For Benin, Kenya and South Africa we have both:
  direct = what the country declares importing
  mirror = what all other countries declare exporting to it
No API call: works on the files of steps 3 and 4.
"""

from __future__ import annotations

import pandas as pd

from aer.config import DATA_PROCESSED

direct = pd.read_csv(DATA_PROCESSED / "step03_imports_direct.csv")
mirror = pd.read_csv(DATA_PROCESSED / "step04_mirror_imports.csv")
for df in (direct, mirror):
    df["period"] = df["period"].astype(int)
    df["cmdCode"] = df["cmdCode"].astype(str).str.zfill(2)

rows = []
for (iso, y), m in mirror.groupby(["iso3", "period"]):
    d = direct[(direct["iso3"] == iso) & (direct["period"] == y)]
    if d.empty:
        continue
    a = d.set_index("cmdCode")["primaryValue"]
    b = m.set_index("cmdCode")["value"]
    a, b = a.align(b, fill_value=0)
    rows.append({
        "iso3": iso, "year": y,
        "direct_bn": a.sum() / 1e9, "mirror_bn": b.sum() / 1e9,
        "gap_pct": 100 * (b.sum() - a.sum()) / a.sum(),
        # 1 = the two sources give exactly the same import STRUCTURE (shares by chapter)
        "structure_corr": (a / a.sum()).corr(b / b.sum()),
    })

comp = pd.DataFrame(rows).round(3)
comp.to_csv(DATA_PROCESSED / "step04_direct_vs_mirror.csv", index=False)
print(comp.to_string(index=False))
print("\nAverage per country:")
print(comp.groupby("iso3")[["gap_pct", "structure_corr"]].mean().round(2).to_string())
