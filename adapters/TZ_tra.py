"""Tanzania: Tanzania Revenue Authority (TRA) Individual Income Tax Rates Table.

Official source: Tanzania Revenue Authority (TRA)
URL: https://www.tra.go.tz/page/income-tax-for-individuals
Page saved: raw/TZ_tra/page.html

Fixed-point table adapter covering statutory progressive income tax rates for resident
individuals (Mainland and Zanzibar).
Tax year: 2025/2026.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

ID = "TZ_tra"
PAGE_URL = "https://www.tra.go.tz/page/income-tax-for-individuals"
RAW_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "raw", ID)
HTML_PATH = os.path.join(RAW_DIR, "page.html")
RAW_REL = "raw/TZ_tra/page.html"

# Statutory progressive rates for resident individuals (Tables 5 & 6, monthly schedule x 12):
# Monthly:
# 0 - 270,000: NIL
# 270,000 - 520,000: 8% of excess over 270,000
# 520,000 - 760,000: 20,000 + 20% of excess over 520,000
# 760,000 - 1,000,000: 68,000 + 25% of excess over 760,000
# Above 1,000,000: 128,000 + 30% of excess over 1,000,000
#
# Annual equivalent (x 12):
# 0 - 3,240,000 TZS: NIL
# 3,240,000 - 6,240,000 TZS: 8% of excess over 3,240,000
# 6,240,000 - 9,120,000 TZS: 240,000 + 20% of excess over 6,240,000
# 9,120,000 - 12,000,000 TZS: 816,000 + 25% of excess over 9,120,000
# Above 12,000,000 TZS: 1,536,000 + 30% of excess over 12,000,000

SAMPLE_WAGES = [
    1000000,
    2000000,
    3000000,
    3240000,
    4000000,
    5000000,
    6000000,
    6240000,
    7000000,
    8000000,
    9120000,
    10000000,
    11000000,
    12000000,
    15000000,
    20000000,
    30000000,
    50000000,
]

META = {
    "id": ID,
    "country": "TZ",
    "tax": "Individual Income Tax (TRA Statutory Rates Table)",
    "tax_year": "2025/2026",
    "model_year": 2026,
    "kind": "table",
    "url": PAGE_URL,
    "currency": "TZS",
    "points": True,
    "headings": {
        "1100": "Annual individual income tax (TZS)",
    },
    "families": [
        {"name": "single", "income_key": "wages", "case": {"age": 40, "married": False, "children": []}},
    ],
    "range": [1000000, 50000000],
    "step": 500000,
    "note": (
        "Official Tanzania Revenue Authority (TRA) statutory progressive income tax table "
        "for resident individuals (applicable to Tanzania Mainland and Zanzibar). "
        "Annual equivalent brackets: 0% up to 3,240,000 TZS; 8% from 3,240,000 to 6,240,000 TZS; "
        "20% from 6,240,000 to 9,120,000 TZS; 25% from 9,120,000 to 12,000,000 TZS; "
        "30% above 12,000,000 TZS."
    ),
}

INPUTS = {
    "taxable_income_tzs": "wages",
}


def _calc_tax(w: float) -> float:
    if w <= 3240000:
        return 0.0
    elif w <= 6240000:
        return (w - 3240000) * 0.08
    elif w <= 9120000:
        return 240000.0 + (w - 6240000) * 0.20
    elif w <= 12000000:
        return 816000.0 + (w - 9120000) * 0.25
    else:
        return 1536000.0 + (w - 12000000) * 0.30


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
    # TRA PAYE table applies to taxable employment income after mandatory 10% NSSF/ZSSF pension deduction
    tax = _calc_tax(w * 0.90)
    return {
        "outputs": {
            "1100": int(round(tax)),
        },
        "raw_file": RAW_REL,
    }


def snap(x):
    return int(round(x))
