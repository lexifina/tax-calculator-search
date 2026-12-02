"""Tasmania State Revenue Office Property Duty Calculator 2026.

Case kind: transfer (property). Heading 4400:Transfer duty (TAS).
Official URL: https://www.tro.tas.gov.au/Calculator/Duty
Endpoint: POST https://www.tro.tas.gov.au/Calculator/CalculateDuty
"""

import os
import sys
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = "AU_troduty_2026"
URL = "https://www.tro.tas.gov.au/Calculator/Duty"
CALCULATE_URL = "https://www.tro.tas.gov.au/Calculator/CalculateDuty"

META = {
    "id": ID,
    "country": "AU",
    "tax": "Tasmania Property Duty, State Revenue Office",
    "tax_year": "2026",
    "model_year": 2026,
    "url": URL,
    "kind": "json-api",
    "case_kind": "transfer",
    "currency": "AUD",
    "headings": {
        "4400:Transfer duty (TAS)": "DutyValue",
    },
    "families": [
        {
            "name": "home_standard",
            "income_key": "price",
            "case": {
                "kind": "transfer",
                "transfer": "property",
                "asset_kind": "home",
                "first_home": False,
                "additional_home": False,
                "non_resident": False,
                "buyer": "individual",
                "region": "TAS",
                "household": {"region": "TAS"},
                "used": True,
                "date": "2026-03-15",
            },
            "range": [50_000, 1_500_000],
        },
    ],
    "range": [50_000, 1_500_000],
    "step": 1_000,
    "edges": [3_000, 25_000, 75_000, 200_000, 375_000, 725_000],
    "law_urls": ["https://www.tro.tas.gov.au/property-and-transfer-duty"],
    "law_keywords": ["Duties Act 2001", "transfer duty", "dutiable value"],
}

INPUTS = {
    "TransactionConsiderationValue": "price",
    "trnDate": "date",
}


def snap(x):
    return int(round(x))


def run(case):
    """Run Tasmania SRO duty calculator for a property transfer case."""
    price = snap(case.get("price", 0))
    raw_date = case.get("date", "2026-03-15")
    if "-" in raw_date:
        parts = raw_date.split("-")
        d_str = f"{parts[2]}/{parts[1]}/{parts[0]}"
    else:
        d_str = raw_date

    payload = {
        "TransactionConsiderationValue": str(price),
        "AgentYesNo": "No",
        "ValuationYesNo": "No",
        "ValuationMarketValue": "0",
        "trnDate": d_str,
        "PIDNo": "0",
        "PIDProportion": "WHO",
        "InterestAcquired": "WHO",
        "FractionNumerator": "1",
        "FractionDenominator": "1",
    }

    def get():
        st, b = fetch(
            CALCULATE_URL,
            "POST",
            payload,
            {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
                "X-Requested-With": "XMLHttpRequest",
            },
        )
        if st != 200:
            raise FetchError(f"HTTP {st}")
        return b

    def parse(b):
        d_ = json.loads(b)
        duty_val = d_.get("DutyValue")
        if duty_val is None:
            raise FetchError(f"no DutyValue in response: {d_}")
        return {"4400:Transfer duty (TAS)": float(duty_val)}

    return cached(ID, {"payload": payload}, get, parse)
