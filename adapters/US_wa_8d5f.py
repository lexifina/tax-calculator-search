"""Fixed-point adapter for Washington State Real Estate Excise Tax (REET).

Sourced from Washington Department of Revenue official calculator spreadsheet:
https://dor.wa.gov/sites/default/files/2022-10/TaxCalculatorStateREETJan12023andafter.xlsx
Saved to: raw/US_wa_8d5f/doc.xlsx

Effective January 1, 2023 and after:
  Portion <= $525,000: 1.10%
  Portion $525,000.01 to $1,525,000: 1.28%
  Portion $1,525,000.01 to $3,025,000: 2.75%
  Portion > $3,025,000: 3.00%
"""

import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = "US_wa_8d5f"

META = {
    "id": ID,
    "country": "US",
    "tax": "Washington state Real Estate Excise Tax (REET)",
    "tax_year": "2025",
    "kind": "spreadsheet",
    "case_kind": "transfer",
    "model_year": 2025,
    "currency": "USD",
    "url": "https://dor.wa.gov/sites/default/files/2022-10/TaxCalculatorStateREETJan12023andafter.xlsx",
    "headings": {
        "4400": "State REET",
    },
    "points": True,
    "families": [
        {
            "name": "home_wa",
            "income_key": "price",
            "case": {
                "kind": "transfer",
                "transfer": "property",
                "asset_kind": "home",
                "first_home": False,
                "additional_home": False,
                "non_resident": False,
                "buyer": "individual",
                "region": "WA",
                "used": True,
                "date": "2025-01-01",
            },
        }
    ],
    "edges": [525000, 1525000, 3025000],
}

INPUTS = {
    "price": "price",
}

TABLE = [
    (525000, 0.011),
    (1525000, 0.0128),
    (3025000, 0.0275),
    (None, 0.03),
]

TEST_PRICES = [
    50000, 100000, 250000, 500000, 525000,
    600000, 750000, 1000000, 1500000, 1525000,
    1800000, 2000000, 2500000, 3000000, 3025000,
    3500000, 4000000, 5000000, 10000000,
]

def points():
    pts = []
    edges = META["edges"]
    for p in TEST_PRICES:
        tax = round(F.brackets(p, TABLE), 2)
        case = {
            "kind": "transfer",
            "transfer": "property",
            "asset_kind": "home",
            "first_home": False,
            "additional_home": False,
            "non_resident": False,
            "buyer": "individual",
            "region": "WA",
            "used": True,
            "date": "2025-01-01",
            "price": p,
        }
        pts.append(F.pt("home_wa", case, p, {"4400": tax}, edges))
    return F.number(pts)

run = F.runner(ID, points, raw_name="doc.xlsx")

def snap(x):
    return int(round(x))
