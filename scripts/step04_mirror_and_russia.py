"""Step 4 — Mirror data, and Russia's exports.

Part A  Mirror imports: for countries with missing declarations, add up what every
        other country declares having EXPORTED to them. Also done for 3 countries
        that DO declare (Benin, Kenya, South Africa) to measure the gap between methods.
Part B  Russia → each African country: what African countries declare importing from Russia.
Part C  Russia → world: what every country declares importing from Russia (Russia itself
        has not published detailed trade data since 2022).
Part D  World exports by chapter: denominator of the RCA (Russia's comparative advantage).

Each part is saved as soon as it is done, so a crash never loses finished work.
"""

from __future__ import annotations

import time

import pandas as pd

from aer.comtrade import ComtradeError, get_trade
from aer.config import DATA_PROCESSED
from aer.countries import africa_table

YEARS = [2019, 2020, 2021, 2022, 2023]
RUSSIA = 643
PAUSE_S = 2.0
# Reporter codes that are groups of countries, not countries: never add them up
NOT_COUNTRIES = {0, 97, 290, 492, 527, 568, 577, 636, 637, 697, 838, 839, 849, 879, 899}

DATA_PROCESSED.mkdir(parents=True, exist_ok=True)
africa = africa_table()
m49_to_iso = dict(zip(africa["m49"], africa["iso3"]))


def ask(label: str, **kw) -> pd.DataFrame:
    try:
        df = get_trade(**kw)
    except ComtradeError as e:
        print(f"    {label}: ERROR {e}")
        return pd.DataFrame()
    finally:
        time.sleep(PAUSE_S)
    if not df.empty:
        df = df[~df["reporterCode"].isin(NOT_COUNTRIES)]
    print(f"    {label}: {len(df):,} rows")
    return df


def sum_by_chapter(df: pd.DataFrame) -> pd.DataFrame:
    return (df.groupby(["period", "cmdCode", "cmdDesc"])
              .agg(value=("primaryValue", "sum"), n_reporters=("reporterCode", "nunique"))
              .reset_index())


# ---------- Part A: mirror imports ----------
coverage = pd.read_csv(DATA_PROCESSED / "step03_coverage.csv", index_col="iso3")
gaps = coverage[[str(y) for y in YEARS]].isna()
need = gaps[gaps.any(axis=1)].index.tolist()
check = ["BEN", "KEN", "ZAF"]  # declare everything: used to compare direct vs mirror
targets = need + [c for c in check if c not in need]
print(f"Part A — mirror imports for {len(targets)} countries: {targets}")

parts = []
for iso in targets:
    m49 = int(africa.loc[africa["iso3"] == iso, "m49"].iloc[0])
    for y in YEARS:
        df = ask(f"{iso} {y}", reporter=None, period=y, flow="X", partner=m49, cmd="AG2")
        if not df.empty:
            parts.append(sum_by_chapter(df).assign(iso3=iso))
mirror = pd.concat(parts, ignore_index=True)
mirror.to_csv(DATA_PROCESSED / "step04_mirror_imports.csv", index=False)
print(f"  saved step04_mirror_imports.csv ({len(mirror):,} rows)\n")

# ---------- Part B: Russia -> Africa (declared by African importers) ----------
print("Part B — Russia → Africa")
declaring = ",".join(str(m) for m in africa["m49"])
parts = []
for y in YEARS:
    df = ask(f"Africa from Russia {y}", reporter=declaring, period=y, flow="M",
             partner=RUSSIA, cmd="AG2")
    if not df.empty:
        parts.append(df.assign(iso3=df["reporterCode"].map(m49_to_iso)))
ru_af = pd.concat(parts, ignore_index=True)
ru_af = ru_af[["iso3", "period", "cmdCode", "cmdDesc", "primaryValue"]].rename(
    columns={"primaryValue": "value"})
ru_af.to_csv(DATA_PROCESSED / "step04_russia_to_africa.csv", index=False)
print(f"  saved step04_russia_to_africa.csv ({len(ru_af):,} rows, "
      f"{ru_af['iso3'].nunique()} countries)\n")

# ---------- Part C: Russia -> world (mirror) ----------
print("Part C — Russia → world (mirror)")
parts = [ask(f"world from Russia {y}", reporter=None, period=y, flow="M", partner=RUSSIA,
             cmd="AG2") for y in YEARS]
ru_world = sum_by_chapter(pd.concat([p for p in parts if not p.empty], ignore_index=True))
ru_world.to_csv(DATA_PROCESSED / "step04_russia_to_world.csv", index=False)
print(f"  saved step04_russia_to_world.csv ({len(ru_world):,} rows)\n")

# ---------- Part D: world exports by chapter ----------
print("Part D — world exports by chapter")
parts = [ask(f"world exports {y}", reporter=None, period=y, flow="X", partner=0, cmd="AG2")
         for y in YEARS]
world = sum_by_chapter(pd.concat([p for p in parts if not p.empty], ignore_index=True))
world.to_csv(DATA_PROCESSED / "step04_world_exports.csv", index=False)
print(f"  saved step04_world_exports.csv ({len(world):,} rows)\n")

# ---------- Check: direct vs mirror ----------
print("Check — direct declarations vs mirror (total imports, bn USD)")
direct = pd.read_csv(DATA_PROCESSED / "step03_imports_direct.csv")
rows = []
for iso in check:
    for y in YEARS:
        d = direct[(direct["iso3"] == iso) & (direct["period"] == y)]["primaryValue"].sum()
        m = mirror[(mirror["iso3"] == iso) & (mirror["period"] == y)]["value"].sum()
        if d and m:
            # same chapters in both: how similar is the import STRUCTURE?
            a = (direct[(direct["iso3"] == iso) & (direct["period"] == y)]
                 .set_index("cmdCode")["primaryValue"])
            b = mirror[(mirror["iso3"] == iso) & (mirror["period"] == y)].set_index(
                "cmdCode")["value"]
            a, b = a.align(b, fill_value=0)
            rows.append({"iso3": iso, "year": y, "direct_bn": d / 1e9, "mirror_bn": m / 1e9,
                         "gap_pct": 100 * (m - d) / d,
                         "share_correlation": (a / a.sum()).corr(b / b.sum())})
comp = pd.DataFrame(rows).round(3)
comp.to_csv(DATA_PROCESSED / "step04_direct_vs_mirror.csv", index=False)
print(comp.to_string(index=False))
