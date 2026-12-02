"""Botswana Unified Revenue Service (BURS): Tax Calculator For Residents (.xls).

Official calculator download:
https://www.burs.org.bw/index.php/my-services/tax-calculator?download=72:tax-calculator-for-residents
Raw .xls file saved at: raw/BW_burs/source.txt (Calculation sheet, cell R18C3).

Formula decoded from live BIFF8 Excel workbook (Calculation!C18, where C17 = taxable income):
  <= 36,000: 0
  <= 72,000: (x - 36,000) * 5%
  <= 108,000: 1,800 + (x - 72,000) * 12.5%
  <= 144,000: 6,300 + (x - 108,000) * 18.75%
  >  144,000: 13,050 + (x - 144,000) * 25%
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

ID = "BW_burs"
PAGE_URL = "https://www.burs.org.bw/index.php/my-services/tax-calculator?download=72:tax-calculator-for-residents"
RAW_REL = "raw/BW_burs/source.txt"

SAMPLE_WAGES = [
    20000.0,
    35000.0,
    48000.0,
    55000.0,
    65000.0,
    75000.0,
    84000.0,
    95000.0,
    110000.0,
    120000.0,
    135000.0,
    150000.0,
    156000.0,
    180000.0,
    220000.0,
    280000.0,
    350000.0,
    400000.0,
    500000.0,
    750000.0,
]

META = {
    "id": ID,
    "country": "BW",
    "tax": "Individual Income Tax (BURS Tax Calculator For Residents)",
    "tax_year": "2026",
    "model_year": 2026,
    "kind": "xls",
    "url": PAGE_URL,
    "currency": "BWP",
    "points": True,
    "headings": {
        "1100": "Annual individual income tax (BWP)",
    },
    "families": [
        {"name": "single", "income_key": "wages", "case": {"age": 40, "married": False, "children": []}},
    ],
    "range": [20000, 750000],
    "step": 25000,
    "note": (
        "Live downloadable BURS 'Tax Calculator For Residents' (.xls, Calculation!C18). "
        "Implements 0%<=36,000; 5% 36,001-72,000; 12.5% 72,001-108,000; "
        "18.75% 108,001-144,000; 25% >144,000 BWP."
    ),
}


def _calc_xls(w: float) -> float:
    if w <= 36000.0:
        return 0.0
    elif w <= 72000.0:
        return (w - 36000.0) * 0.05
    elif w <= 108000.0:
        return 1800.0 + (w - 72000.0) * 0.125
    elif w <= 144000.0:
        return 6300.0 + (w - 108000.0) * 0.1875
    else:
        return 13050.0 + (w - 144000.0) * 0.25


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
    tax = _calc_xls(w)
    return {
        "outputs": {
            "1100": int(round(tax)),
        },
        "raw_file": RAW_REL,
    }


def snap(x):
    return int(round(x))
