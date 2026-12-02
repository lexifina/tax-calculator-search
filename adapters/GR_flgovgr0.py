"""Greece: Tax Year 2026 Personal Income Tax (Law 4172/2013 Arts. 15, 16 as amended by Law 5246/2025 Art. 3,
Law 5045/2023 Art. 43, Law 4646/2019 Art. 9) and Employee e-EFKA SSC (Law 5162/2024 Art. 12, Circ. 4/30.01.2026).
Secondary source (Route 3 — official tables): held official Greek Government Gazette (FEK) PDFs and e-EFKA Circular 4/2026.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = "GR_flgovgr0"
ORIG_URL = "https://www.gov.gr/ipiresies/periousia-kai-phorologia/phorologia-politon/endeiktikos-upologismos-phorou"
SOURCE_URL = "https://www.et.gr/"

FAMILIES = [
    {"name": "single", "income_key": "wages", "case": {"age": 35, "children": []}},
    {"name": "young_24", "income_key": "wages", "case": {"age": 24, "children": []}},
    {"name": "young_28", "income_key": "wages", "case": {"age": 28, "children": []}},
    {"name": "single_2c", "income_key": "wages", "case": {"age": 35, "children": [6, 9]}},
    {"name": "single_4c", "income_key": "wages", "case": {"age": 35, "children": [4, 7, 10, 13]}},
]

META = {
    "id": ID,
    "country": "GR",
    "tax": "Personal Income Tax & Employee e-EFKA Social Security (2026)",
    "tax_year": "2026",
    "model_year": 2026,
    "kind": "official-tables",
    "case_kind": "household",
    "url": ORIG_URL,
    "currency": "EUR",
    "points": True,
    "headings": {
        "1100:incomeTax": "Net annual personal income tax on employment income (Arts. 15 & 16 KFE, Law 5246/2025)",
        "2100:employeeSocial": "Annual employee e-EFKA social security contributions (13.37%, cap EUR 93,143.28/yr)",
    },
    "families": FAMILIES,
    "secondary_source": {
        "route": 3,
        "url": SOURCE_URL,
        "snapshot": "e11fecc0d93edb3da253d0d9f653a1454d3eb355f5b8e219046e37c772b0f0dd",
        "note": (
            "Held official Greek statutes & circular in raw/GR_flgovgr0/source.txt: "
            "Law 5246/2025 Art. 3 (FEK A' 198/11.11.2025), Law 5045/2023 Art. 43 (FEK A' 136/29.07.2023), "
            "Law 4646/2019 Art. 9 (FEK A' 201/12.12.2019), Law 5162/2024 Art. 12 (FEK A' 198/05.12.2024), "
            "and e-EFKA Circular 4/30.01.2026."
        ),
    },
}

INPUTS = {
    "Gross annual wages (EUR)": "wages",
    "Taxpayer age (years)": "age (youth rates apply for age <= 25 and 26-30)",
    "Dependent children": "children (list of ages; affects 10k-30k rates and Art. 16 tax credit)",
}

EFKA_EMP_RATE = 0.1337
EFKA_ANNUAL_CAP = 7761.94 * 12  # 93,143.28 EUR/yr (e-EFKA Circ. 4/30.01.2026)

BASE_CREDIT = {0: 777.0, 1: 900.0, 2: 1120.0, 3: 1340.0, 4: 1580.0, 5: 1780.0}


def _compute(wages, age, children):
    n_c = len(children)
    ssc = round(min(wages, EFKA_ANNUAL_CAP) * EFKA_EMP_RATE, 2)
    taxable = max(0.0, wages - ssc)

    # Art. 15(1) KFE as replaced by Law 5246/2025 Art. 3 (from tax year 2026)
    if age <= 25 or n_c >= 4:
        r1 = 0.0
        r2 = 0.0
    elif 26 <= age <= 30:
        r1 = 0.09
        r2 = 0.09
    else:
        r1 = 0.09
        r2 = {0: 0.20, 1: 0.18, 2: 0.16, 3: 0.09}[n_c]

    r3 = max(0.0, 0.26 - 0.02 * n_c)
    table = [
        (10000.0, r1),
        (20000.0, r2),
        (30000.0, r3),
        (40000.0, 0.34),
        (60000.0, 0.39),
        (None, 0.44),
    ]
    gross_tax = F.brackets(taxable, table)

    # Art. 16(1)-(2) KFE (Law 4646/2019 Art. 9 + Law 5045/2023 Art. 43)
    base_cr = BASE_CREDIT[n_c] if n_c <= 5 else BASE_CREDIT[5] + 220.0 * (n_c - 5)
    if taxable > 12000.0 and n_c < 5:
        reduction = 20.0 * ((taxable - 12000.0) / 1000.0)
        credit = max(0.0, base_cr - reduction)
    else:
        credit = base_cr

    net_tax = max(0.0, gross_tax - credit)
    return {
        "1100:incomeTax": round(net_tax, 2),
        "2100:employeeSocial": round(ssc, 2),
    }


def points():
    pts = []
    grids = [
        ("single", {"age": 35, "children": []}, [15000, 25000, 35000, 45000, 75000, 110000]),
        ("young_24", {"age": 24, "children": []}, [35000, 45000, 60000, 80000]),
        ("young_28", {"age": 28, "children": []}, [25000, 35000, 45000, 75000]),
        ("single_2c", {"age": 35, "children": [6, 9]}, [25000, 35000, 45000, 75000]),
        ("single_4c", {"age": 35, "children": [4, 7, 10, 13]}, [35000, 45000, 60000, 80000]),
    ]
    edges = [10000, 12000, 20000, 30000, 40000, 60000, 93143]
    for fam_name, base_case, wages_list in grids:
        for w in wages_list:
            case = dict(base_case)
            case["wages"] = w
            outs = _compute(w, base_case["age"], base_case["children"])
            pts.append(F.pt(fam_name, case, w, outs, edges=edges))
    return F.number(pts)


run = F.runner(ID, points)
