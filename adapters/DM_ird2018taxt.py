"""Dominica: Inland Revenue Division PAYE Guide & Tax Tables (2018-).
URL: https://ird.gov.dm/images/documents/2018_tax_tables.pdf
Statute: Commonwealth of Dominica Income Tax Act, Fourth Schedule (effective 1 January 2018).
Fixed-point adapter. Source saved locally in raw/DM_ird2018taxt/doc.pdf.
Official employer withholding tax guide and tables:
- Resident Allowance: XCD 30,000 tax-free allowance
- First XCD 20,000 above allowance (30,001 - 50,000): 15%
- Next XCD 30,000 (50,001 - 80,000): 25%
- Excess over XCD 80,000: 35%
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = "DM_ird2018taxt"
URL = "https://ird.gov.dm/images/documents/2018_tax_tables.pdf"

META = {
    "id": ID,
    "country": "DM",
    "tax": "Dominica PAYE Tax Tables (2018-)",
    "tax_year": "2018-",
    "model_year": 2025,
    "kind": "pdf-example",
    "case_kind": "household",
    "points": True,
    "currency": "XCD",
    "url": URL,
    "headings": {
        "1100": "Dominica PAYE income tax withholding (annualized)",
    },
    "families": [
        {"name": "employee", "income_key": "wages", "case": {"age": 35, "married": False, "children": []}},
    ],
    "range": [20000, 200000],
    "step": 5000,
    "edges": [30000, 50000, 80000],
    "note": "Official IRD PAYE Guide & Tax Tables (effective 1 Jan 2018, Fourth Schedule of Income Tax Act).",
}

INPUTS = {
    "annual gross wages": "wages",
}

EDGES = [30000, 50000, 80000]

SAMPLE_WAGES = [
    20000, 25000, 30000,
    31000, 32000, 35000, 40000, 45000, 50000,
    55000, 60000, 65000, 70000, 75000, 80000,
    85000, 90000, 100000, 110000, 120000, 124000,
    140000, 160000, 180000, 200000, 207600,
]


def calc_tax(w):
    if w <= 30000:
        return 0.0
    elif w <= 50000:
        return (w - 30000) * 0.15
    elif w <= 80000:
        return 3000.0 + (w - 50000) * 0.25
    else:
        return 10500.0 + (w - 80000) * 0.35


def points():
    pts = []
    for w in SAMPLE_WAGES:
        tx = round(calc_tax(w), 2)
        pts.append(
            F.pt(
                "employee",
                {"wages": w, "age": 35, "married": False, "children": []},
                w,
                {"1100": tx},
                EDGES,
            )
        )
    return F.number(pts)


_fixed_runner = F.runner(ID, points, raw_name="doc.pdf")


def run(case):
    if "pt" in case:
        return _fixed_runner(case)
    w = float(case.get("wages", 0))
    ann_tx = calc_tax(w)
    raw_path = os.path.join(F.raw_dir(ID), "doc.pdf")
    return {
        "outputs": {"1100": float(round(ann_tx, 2))},
        "raw_file": raw_path,
    }


def snap(x):
    return int(round(x))
