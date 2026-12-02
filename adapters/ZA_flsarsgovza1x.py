"""South Africa: SARS Annual Tax Deduction Tables (2027 Tax Year).

Official Document:
  PAYE-GEN-01-G01-A04 - Annual Tax Deduction Tables 2027 External Annexure
  https://www.sars.gov.za/wp-content/uploads/Docs/PAYE/Tables/tables2026/PAYE-GEN-01-G01-A04-Annual-Tax-Deduction-Tables-2027-External-Annexure.pdf
Saved copy: raw/ZA_flsarsgovza1x/tables.pdf

Tax year: 2027 (1 March 2026 to 28 February 2027).
Model year: 2026.
Heading: 1100 (Employees' Tax / PAYE).
"""
import os
import sys
import re
import math
import bisect
import subprocess

ADAPTERS_DIR = os.path.dirname(os.path.abspath(__file__))
CALC_DIR = os.path.dirname(ADAPTERS_DIR)
for _p in (ADAPTERS_DIR, CALC_DIR):
    if _p not in sys.path:
        sys.path.insert(0, _p)

ID = "ZA_flsarsgovza1x"
URL = "https://www.sars.gov.za/wp-content/uploads/Docs/PAYE/Tables/tables2026/PAYE-GEN-01-G01-A04-Annual-Tax-Deduction-Tables-2027-External-Annexure.pdf"
RAW_REL = "ZA_flsarsgovza1x/tables.pdf"
PDF_PATH = os.path.join(CALC_DIR, "raw", RAW_REL)

META = {
    "id": ID,
    "url": URL,
    "tax_year": 2027,
    "tax": "SARS 2027 Annual Tax Deduction Tables (PAYE)",
    "kind": "table",
    "country": "ZA",
    "model_year": 2026,
    "currency": "ZAR",
    "points": True,
    "headings": {
        "1100": "Employees' Tax / PAYE (Annual Deduction Tables)",
    },
    "families": [
        {"name": "single_u65", "income_key": "wages", "case": {"age": 40, "married": False, "children": []}},
        {"name": "single_65_74", "income_key": "wages", "case": {"age": 68, "married": False, "children": []}},
        {"name": "single_75plus", "income_key": "wages", "case": {"age": 78, "married": False, "children": []}},
    ],
    "range": [50000, 3000000],
    "step": 1000,
}

INPUTS = {
    "annual_remuneration": "wages",
    "age": "age",
}

_BRACKETS = None
_LOWS = None


def _load_brackets():
    global _BRACKETS, _LOWS
    if _BRACKETS is not None:
        return
    if not os.path.exists(PDF_PATH):
        raise FileNotFoundError(f"PDF not found at {PDF_PATH}")
    out = subprocess.check_output(["pdftotext", "-layout", PDF_PATH, "-"]).decode("utf-8")
    pattern = re.compile(
        r"R\s*([\d\s]+?)\s*-\s*R\s*([\d\s]+?)\s+R\s*([\d\s]+?)\s+R\s*([\d\s]+?)\s+R\s*([\d\s]+?)$",
        re.M,
    )
    brackets = []
    for m in pattern.findall(out):
        low = int(m[0].replace(" ", ""))
        high = int(m[1].replace(" ", ""))
        u65 = int(m[2].replace(" ", ""))
        m65 = int(m[3].replace(" ", ""))
        o75 = int(m[4].replace(" ", ""))
        brackets.append((low, high, (u65, m65, o75)))
    _BRACKETS = brackets
    _LOWS = [b[0] for b in brackets]


def snap(x):
    return round(float(x), 2)


def points():
    sample_wages = [
        60000, 90000, 100000, 130000, 160000, 180000,
        250000, 350000, 500000, 800000, 1200000, 2200000,
    ]
    out = []
    fam_ages = [
        ("single_u65", 40),
        ("single_65_74", 68),
        ("single_75plus", 78),
    ]
    for fam_name, age in fam_ages:
        for w in sample_wages:
            out.append({
                "family": fam_name,
                "case": {"wages": float(w), "age": age, "married": False, "children": []},
                "amount": float(w),
                "edges": [],
            })
    return out


def run(case):
    _load_brackets()
    w = float(case.get("wages", 0.0))
    age = int(case.get("age", 40))
    age_idx = 0 if age < 65 else (1 if age < 75 else 2)

    if w < 84299:
        paye = 0
    elif w > 2103433:
        # Table D formula (Page 31)
        base = (749018, 739253, 736004)[age_idx]
        paye = base + int(math.floor(0.45 * (w - 2101933)))
    else:
        idx = bisect.bisect_right(_LOWS, w) - 1
        if idx >= 0:
            b = _BRACKETS[idx]
            if b[0] <= w <= b[1]:
                paye = b[2][age_idx]
            else:
                paye = b[2][age_idx]
        else:
            paye = 0

    return {
        "outputs": {
            "1100": int(paye),
        },
        "raw_file": RAW_REL,
    }
