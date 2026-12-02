"""Malaysia LHDNM: Kalkulator Cukai Pendapatan Individu Pemastautin Tahun Taksiran 2025.

Official Spreadsheet:
  Lembaga Hasil Dalam Negeri Malaysia (LHDNM / HASiL)
  kalkulator-cukai-tahun-taksiran-2025.xlsx
  URL: https://www.hasil.gov.my/wp-content/uploads/kalkulator-cukai-tahun-taksiran-2025.xlsx
Saved copy: raw/MY_hasilkalkulator10/template.xlsx

Statutory Basis:
  - Income Tax Act 1967 (Act 53):
    - Section 45A / 47(1): Spouse relief (RM 4,000)
    - Section 46(1)(a): Individual relief (RM 9,000)
    - Section 48: Child relief (RM 2,000 per qualifying child under 18)
    - Section 6A: Individual rebate (RM 400) and spouse rebate (RM 400) for chargeable income <= RM 35,000
    - Schedule 1 Part 1: Progressive resident individual rates for YA 2025

Tax year: 2025.
Model year: 2025.
Heading: 1100 (Cukai Dikenakan / Income Tax Payable).
"""
import os
import sys

ADAPTERS_DIR = os.path.dirname(os.path.abspath(__file__))
CALC_DIR = os.path.dirname(ADAPTERS_DIR)
for _p in (ADAPTERS_DIR, CALC_DIR):
    if _p not in sys.path:
        sys.path.insert(0, _p)

ID = "MY_hasilkalkulator10"
URL = "https://www.hasil.gov.my/wp-content/uploads/kalkulator-cukai-tahun-taksiran-2025.xlsx"
RAW_REL = "MY_hasilkalkulator10/template.xlsx"

META = {
    "id": ID,
    "url": URL,
    "tax_year": 2025,
    "tax": "LHDNM Individual Resident Income Tax 2025",
    "kind": "spreadsheet",
    "country": "MY",
    "model_year": 2025,
    "currency": "MYR",
    "points": True,
    "headings": {
        "1100": "Cukai Dikenakan (Tax Payable)",
    },
    "families": [
        {"name": "single_no_children", "income_key": "wages", "case": {"age": 35, "married": False, "children": []}},
        {"name": "married_no_children", "income_key": "wages", "case": {"age": 35, "married": True, "children": []}},
        {"name": "married_2children", "income_key": "wages", "case": {"age": 35, "married": True, "children": [8, 12]}},
    ],
    "range": [20000, 1000000],
    "step": 5000,
}


def snap(x):
    return round(float(x), 2)


def points():
    sample_wages = [
        20000.0, 30000.0, 35000.0, 45000.0, 50000.0, 60000.0,
        75000.0, 100000.0, 150000.0, 250000.0, 500000.0, 1000000.0,
    ]
    out = []
    fam_configs = [
        ("single_no_children", False, []),
        ("married_no_children", True, []),
        ("married_2children", True, [8, 12]),
    ]
    for fam_name, married, children in fam_configs:
        for w in sample_wages:
            out.append({
                "family": fam_name,
                "case": {
                    "wages": float(w),
                    "age": 35,
                    "married": married,
                    "children": list(children),
                },
                "amount": float(w),
                "edges": [],
            })
    return out


def run(case):
    w = float(case.get("wages", 0.0))
    married = bool(case.get("married", False))
    children = case.get("children", [])
    num_children = len(children) if isinstance(children, list) else int(children or 0)

    # 1. Total relief (Sheet 1 Row 81, SUM(J34, I35:I80))
    # Row 34: Individual relief RM 9,000
    relief = 9000.0
    # Row 72: Spouse relief RM 4,000 (if married and spouse has no income / separate assessment not elected)
    if married:
        relief += 4000.0
    # Row 74: Child relief RM 2,000 per child under 18 (from Sheet 2 Kalkulator Anak Row 8)
    relief += num_children * 2000.0

    # Chargeable income (Pendapatan Bercukai, Sheet 1 Row 82: MAX(0, wages - relief))
    ci = max(0.0, w - relief)

    # 2. Tax on chargeable income (Sheet 1 Rows 86-88, Schedule 1 progressive rates)
    # G114:J123
    if ci <= 5000.0:
        tax_before = 0.0
    elif ci <= 20000.0:
        tax_before = (ci - 5000.0) * 0.01
    elif ci <= 35000.0:
        tax_before = 150.0 + (ci - 20000.0) * 0.03
    elif ci <= 50000.0:
        tax_before = 600.0 + (ci - 35000.0) * 0.06
    elif ci <= 70000.0:
        tax_before = 1500.0 + (ci - 50000.0) * 0.11
    elif ci <= 100000.0:
        tax_before = 3700.0 + (ci - 70000.0) * 0.19
    elif ci <= 400000.0:
        tax_before = 9400.0 + (ci - 100000.0) * 0.25
    elif ci <= 600000.0:
        tax_before = 84400.0 + (ci - 400000.0) * 0.26
    elif ci <= 2000000.0:
        tax_before = 136400.0 + (ci - 600000.0) * 0.28
    else:
        tax_before = 528400.0 + (ci - 2000000.0) * 0.30

    # 3. Rebates (Sheet 1 Rows 92-94)
    # D1 Individual rebate (Row 92): IF(ci=0, 0, IF(ci<=35000, 400, 0))
    # D2 Spouse rebate (Row 93): IF(I72+L92=4400, 400, 0)
    rebate = 0.0
    if 0.0 < ci <= 35000.0:
        rebate += 400.0
        if married:
            rebate += 400.0

    # Total tax payable (Row 95: IF(L88 - rebates > 0, L88 - rebates, 0))
    tax = max(0.0, tax_before - rebate)

    return {
        "outputs": {
            "1100": snap(tax),
        },
        "raw_file": RAW_REL,
    }
