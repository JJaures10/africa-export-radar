"""Small client for the UN Comtrade API (v1).

One request = one question: "what did REPORTER import/export from PARTNER, in YEAR,
for these PRODUCTS?". The answer is a table with one row per product.
"""

from __future__ import annotations

import time

import pandas as pd
import requests

from aer.config import get_api_key

BASE_URL = "https://comtradeapi.un.org/data/v1/get/C/A/HS"  # C = goods, A = annual, HS codes

# Columns we keep from the (long) API answer, with a plain-language meaning
KEEP = {
    "reporterCode": "code of the country that reports the data",
    "reporterISO": "its ISO-3 code",
    "reporterDesc": "its name",
    "flowCode": "M = import, X = export",
    "partnerCode": "trading partner (0 = World, i.e. all partners together)",
    "partnerISO": "partner ISO-3 code",
    "partnerDesc": "partner name",
    "period": "year",
    "cmdCode": "product code (HS)",
    "cmdDesc": "product name",
    "primaryValue": "trade value in US dollars",
    "netWgt": "net weight in kg",
    "isAggregate": "True if the row is a total of other rows",
}


MAX_ROWS = 100_000  # the API never returns more rows than this in one answer


class ComtradeError(RuntimeError):
    pass


def get_trade(
    reporter: int | str | None,
    period: int | str,
    flow: str = "M",
    partner: int | str | None = 0,
    cmd: str = "AG2",
    retries: int = 4,
) -> pd.DataFrame:
    """Ask Comtrade one question and return the answer as a table.

    reporter: UN M49 code of the country (e.g. 204 = Benin), several codes "204,566",
              or None = every country of the world (used for mirror data)
    period:   year, e.g. 2023
    flow:     "M" imports or "X" exports
    partner:  0 = World (all partners together), a country code (643 = Russia),
              or None = every partner separately
    cmd:      "TOTAL", "AG2" (all 2-digit HS chapters), "AG4", or explicit codes "10,31"
    """
    params = {
        "reporterCode": reporter,
        "period": period,
        "flowCode": flow,
        "partnerCode": partner,
        "partner2Code": 0,
        "customsCode": "C00",
        "motCode": 0,
        "cmdCode": cmd,
        "includeDesc": "true",
    }
    if reporter is None:
        del params["reporterCode"]  # no reporter = all reporters
    if partner is None:
        del params["partnerCode"]  # no partner = one row per partner
    headers = {"Ocp-Apim-Subscription-Key": get_api_key()}
    last = "unknown error"
    for attempt in range(1, retries + 1):
        try:
            r = requests.get(BASE_URL, params=params, headers=headers, timeout=120)
        except requests.RequestException as e:  # timeout, connection reset...
            last = f"network error: {type(e).__name__}"
            time.sleep(15 * attempt)  # wait longer after each failure
            continue
        if r.status_code == 429 or r.status_code >= 500:  # busy server: wait and retry
            last = f"HTTP {r.status_code}"
            time.sleep(15 * attempt)
            continue
        if r.status_code != 200:
            # never include the headers (they contain the key) in the error
            raise ComtradeError(f"HTTP {r.status_code}: {r.text[:300]}")
        payload = r.json()
        if payload.get("error"):
            raise ComtradeError(str(payload["error"])[:300])
        rows = payload.get("data") or []
        if len(rows) >= MAX_ROWS:
            raise ComtradeError(f"answer cut at {len(rows)} rows: ask a smaller question")
        df = pd.DataFrame(rows)
        return df[[c for c in KEEP if c in df.columns]] if not df.empty else df
    raise ComtradeError(f"gave up after {retries} attempts ({last})")
