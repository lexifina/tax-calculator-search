"""Ghana: Ghana Revenue Authority (GRA) PAYE Withholding Tax Rates Table.

Official source: Ghana Revenue Authority (GRA)
URL: https://gra.gov.gh/domestic-tax/paye/
Page saved: raw/GH_flgragovgh0/page.html

Fixed-point table adapter covering statutory progressive PAYE withholding tax rates.
Tax year: 2020 (as published on official GRA portal).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

ID = "GH_flgragovgh0"
PAGE_URL = "https://gra.gov.gh/domestic-tax/paye/"
RAW_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "raw", ID)
HTML_PATH = os.path.join(RAW_DIR, "page.html")
RAW_REL = "raw/GH_flgragovgh0/page.html"

# Annual statutory cumulative brackets published by GRA (Year 2020 schedule):
# First  3,828 GHS: 0%    (Tax: 0,      Cum income: 3,828,   Cum tax: 0)
# Next   1,200 GHS: 5%    (Tax: 60,     Cum income: 5,028,   Cum tax: 60)
# Next   1,440 GHS: 10%   (Tax: 144,    Cum income: 6,468,   Cum tax: 204)
# Next  36,000 GHS: 17.5% (Tax: 6,300,  Cum income: 42,468,  Cum tax: 6,504)
# Next 197,532 GHS: 25%   (Tax: 49,383, Cum income: 240,000, Cum tax: 55,887)
# Exceeding 240,000 GHS: 30%

SAMPLE_WAGES = [
    3000,
    3828,
    4500,
    5028,
    6000,
    6468,
    10000,
    20000,
    30000,
    42468,
    60000,
    100000,
    150000,
    200000,
    240000,
    300000,
    500000,
]

META = {
    "id": ID,
    "country": "GH",
    "tax": "PAYE Withholding Tax Rates Table",
    "tax_year": "2020",
    "model_year": 2025,
    "kind": "table",
    "url": PAGE_URL,
    "currency": "GHS",
    "points": True,
    "headings": {
        "1100": "Annual PAYE income tax (GHS)",
    },
    "families": [
        {"name": "single", "income_key": "wages", "case": {"age": 40, "married": False, "children": []}},
    ],
    "range": [3000, 500000],
    "step": 10000,
    "note": (
        "Official Ghana Revenue Authority statutory progressive PAYE withholding tax table. "
        "Applies annual cumulative brackets (0% to 3,828 GHS, 5% to 5,028 GHS, 10% to 6,468 GHS, "
        "17.5% to 42,468 GHS, 25% to 240,000 GHS, 30% above 240,000 GHS)."
    ),
}

INPUTS = {
    "chargeable_income_ghs": "wages",
}


def _calc_paye(w: float) -> float:
    if w <= 0:
        return 0.0
    if w <= 3828:
        return 0.0
    elif w <= 5028:
        return (w - 3828) * 0.05
    elif w <= 6468:
        return 60.0 + (w - 5028) * 0.10
    elif w <= 42468:
        return 204.0 + (w - 6468) * 0.175
    elif w <= 240000:
        return 6504.0 + (w - 42468) * 0.25
    else:
        return 55887.0 + (w - 240000) * 0.30


def points():
    pts = []
    for w in SAMPLE_WAGES:
        pts.append({
            "family": "single",
            "case": {"wages": float(w), "age": 40, "married": False, "children": []},
            "amount": float(w),
            "edges": [],
        })
    return pts


def run(case):
    w = float(case.get("wages", 0.0))
    tax = _calc_paye(w)
    return {
        "outputs": {
            "1100": int(round(tax)),
        },
        "raw_file": RAW_REL,
    }


def snap(x):
    return int(round(x))
