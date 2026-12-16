"""Step 5 — Economic profile of the 54 countries (World Bank, World Development Indicators).

Free public API, no key needed. One request per indicator for all 54 countries.

Writes:
  data/processed/step05_wdi_long.csv   one row per country × indicator × year
  data/processed/step05_wdi.csv        one row per country: 2019–2023 average of each indicator
"""

from __future__ import annotations

import time

import pandas as pd
import requests

from aer.config import DATA_PROCESSED
from aer.countries import africa_table

INDICATORS = {
    "NY.GDP.PCAP.CD": "gdp_per_capita",      # GDP per capita, current US$
    "SP.POP.TOTL": "population",             # total population
    "NY.GDP.MKTP.KD.ZG": "gdp_growth",       # GDP growth, annual %
    "NE.IMP.GNFS.ZS": "imports_pct_gdp",     # imports of goods & services, % of GDP
}
YEARS = "2019:2023"

africa = africa_table()
codes = ";".join(africa["iso3"])


def fetch(indicator: str) -> list[dict]:
    url = f"https://api.worldbank.org/v2/country/{codes}/indicator/{indicator}"
    params = {"date": YEARS, "format": "json", "per_page": 1000}
    for attempt in range(1, 5):
        try:
            r = requests.get(url, params=params, timeout=60)
            if r.status_code == 200:
                meta, rows = r.json()
                return rows or []
        except requests.RequestException:
            pass
        time.sleep(10 * attempt)
    raise RuntimeError(f"World Bank API unavailable for {indicator}")


records = []
for code, name in INDICATORS.items():
    rows = fetch(code)
    for row in rows:
        records.append({"iso3": row["countryiso3code"], "indicator": name,
                        "year": int(row["date"]), "value": row["value"]})
    filled = sum(r["value"] is not None for r in rows)
    print(f"{name:<16} {filled}/{len(rows)} values filled")

long = pd.DataFrame(records)
DATA_PROCESSED.mkdir(parents=True, exist_ok=True)
long.to_csv(DATA_PROCESSED / "step05_wdi_long.csv", index=False)

# Average over the years that have a value, and count those years
wide = long.pivot_table(index="iso3", columns="indicator", values="value", aggfunc="mean")
n_years = long.dropna(subset=["value"]).pivot_table(index="iso3", columns="indicator",
                                                    values="year", aggfunc="count")
wdi = africa.set_index("iso3")[["name_en"]].join(wide[list(INDICATORS.values())])
wdi = wdi.join(n_years.add_prefix("years_"))
wdi.to_csv(DATA_PROCESSED / "step05_wdi.csv")

print("\nMissing averages (no year at all):")
for col in INDICATORS.values():
    miss = wdi.index[wdi[col].isna()].tolist()
    print(f"  {col:<16} {miss if miss else 'none'}")
print("\nPreview:")
print(wdi[list(INDICATORS.values())].describe().round(1).to_string())
