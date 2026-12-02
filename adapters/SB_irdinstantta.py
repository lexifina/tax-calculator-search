"""Solomon Islands: Inland Revenue Division (IRD) Instant Tax Calculator ($30,080 Personal Tax Exemption).
URL: https://www.ird.gov.sb/wp-content/uploads/2026/05/Instant-Tax-Calculator-Threshold-30080-1.xls
Statute: Solomon Islands Income Tax Act (Cap. 123), ss. 28, 32, Fifth Schedule.
Fixed-point adapter. Source saved locally in raw/SB_irdinstantta/calc.xls.
Official employer withholding tax calculator spreadsheet for personal tax exemption of SBD 30,080 per annum.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = "SB_irdinstantta"
URL = "https://www.ird.gov.sb/wp-content/uploads/2026/05/Instant-Tax-Calculator-Threshold-30080-1.xls"

META = {
    "id": ID,
    "country": "SB",
    "tax": "Solomon Islands Instant Tax Calculator ($30,080 threshold)",
    "tax_year": "2020-",
    "model_year": 2025,
    "kind": "spreadsheet",
    "case_kind": "household",
    "points": True,
    "currency": "SBD",
    "url": URL,
    "headings": {
        "1100": "Solomon Islands PAYE income tax withholding (annualized)",
    },
    "families": [
        {"name": "employee", "income_key": "wages", "case": {"age": 35, "married": False, "children": []}},
    ],
    "range": [10000, 160000],
    "step": 1000,
    "edges": [30080, 45080, 60080, 90080],
    "note": "Official IRD Instant Tax Calculator Spreadsheet (Threshold $30,080, effective 1 Jan 2020).",
}

INPUTS = {
    "annual gross wages": "wages",
}

EDGES = [30080, 45080, 60080, 90080]

BRACKETS = [(15000.0, 0.11), (30000.0, 0.23), (60000.0, 0.35), (None, 0.40)]


def calc_tax(w):
    taxable = max(0.0, float(w) - 30080.0)
    return F.brackets(taxable, BRACKETS)


SAMPLE_WAGES = [
    10000, 15000, 20000, 25000, 30000, 30080,
    32000, 35000, 38000, 40000, 42000, 45000, 45080,
    48000, 50000, 52000, 55000, 58000, 60000, 60080,
    65000, 70000, 75000, 80000, 85000, 90000, 90080,
    95000, 100000, 110000, 120000, 130000, 140000, 150000, 160000,
]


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


_fixed_runner = F.runner(ID, points, raw_name="calc.xls")


def run(case):
    if "pt" in case:
        return _fixed_runner(case)
    w = float(case.get("wages", 0))
    ann_tx = calc_tax(w)
    raw_path = os.path.join(F.raw_dir(ID), "calc.xls")
    return {
        "outputs": {"1100": float(round(ann_tx, 2))},
        "raw_file": raw_path,
    }


def snap(x):
    return int(round(x))
