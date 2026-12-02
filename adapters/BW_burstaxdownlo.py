"""Botswana Unified Revenue Service (BURS): Tax Table 2026 / Guidance Notes.

Official source: Botswana Unified Revenue Service (BURS)
URL: https://burs.org.bw/index.php/tax/tax-downloads?download=953:tax-table-2026
Page saved: raw/BW_burstaxdownlo/page.html
Source document text: raw/BW_burstaxdownlo/source.txt

Fixed-point table adapter covering Part II Table I:
Annual Tax Deduction Table for Resident Employees (tax year 2026-27, effective 1 July 2026).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

ID = "BW_burstaxdownlo"
PAGE_URL = "https://burs.org.bw/index.php/tax/tax-downloads?download=953:tax-table-2026"
RAW_REL = "raw/BW_burstaxdownlo/page.html"

# Statutory progressive rates for resident individuals (Part II, Table I):
# 0 to 48,000: Nil
# 48,001 to 84,000: 0 + 5% of excess over P48,000
# 84,001 to 120,000: 1,800 + 12.5% of excess over P84,000
# 120,001 to 156,000: 6,300 + 18.75% of excess over P120,000
# 156,001 to 400,000: 13,050 + 25% of excess over P156,000
# 400,001 and above: 74,050 + 27.5% excess over P400,000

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
    "tax": "Individual Income Tax (BURS Resident Annual Deduction Table)",
    "tax_year": "2026/2027",
    "model_year": 2026,
    "kind": "table",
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
        "Official Botswana Unified Revenue Service (BURS) statutory progressive income tax table "
        "for resident employees (effective 1 July 2026, Tax Year 2026-2027). "
        "Brackets: 0% up to 48,000 Pula; 5% from 48,001 to 84,000 Pula; "
        "12.5% from 84,001 to 120,000 Pula; 18.75% from 120,001 to 156,000 Pula; "
        "25% from 156,001 to 400,000 Pula; 27.5% above 400,000 Pula."
    ),
}

INPUTS = {
    "taxable_income_bwp": "wages",
}


def _calc_tax(w: float) -> float:
    if w <= 48000.0:
        return 0.0
    elif w <= 84000.0:
        return (w - 48000.0) * 0.05
    elif w <= 120000.0:
        return 1800.0 + (w - 84000.0) * 0.125
    elif w <= 156000.0:
        return 6300.0 + (w - 120000.0) * 0.1875
    elif w <= 400000.0:
        return 13050.0 + (w - 156000.0) * 0.25
    else:
        return 74050.0 + (w - 400000.0) * 0.275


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
    tax = _calc_tax(w)
    return {
        "outputs": {
            "1100": int(round(tax)),
        },
        "raw_file": RAW_REL,
    }


def snap(x):
    return int(round(x))
