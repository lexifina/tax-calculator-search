"""United States (Missouri): 2026 Missouri Income Tax Withholding Formula (Form MO W-4 / Withholding Formula 2026).
Secondary source (Route 3 — official tables): Missouri Department of Revenue 2026 Withholding Formula PDF.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = "US_mytax04sj9cpyk3"
ORIG_URL = "https://mytax.mo.gov/rptp/portal/home/withholding-calculator/"
SOURCE_URL = "https://dor.mo.gov/forms/Withholding%20Formula_2026.pdf"

FAMILIES = [
    {"name": "single", "income_key": "wages", "case": {"age": 40, "household": {"state": "MO"}}},
    {
        "name": "married_spouse_not_working",
        "income_key": "wages",
        "case": {"age": 40, "married": True, "spouse": {"age": 40, "wages": 0}, "household": {"state": "MO"}},
    },
    {
        "name": "married_spouse_works",
        "income_key": "wages",
        "case": {"age": 40, "married": True, "spouse": {"age": 40, "wages": 30000}, "household": {"state": "MO"}},
    },
    {
        "name": "head_of_household",
        "income_key": "wages",
        "case": {"age": 40, "children": [8], "household": {"state": "MO"}},
    },
]

META = {
    "id": ID,
    "country": "US",
    "tax": "Missouri state income tax withholding (2026 Withholding Formula)",
    "tax_year": "2026",
    "model_year": 2026,
    "kind": "official-tables",
    "case_kind": "household",
    "url": ORIG_URL,
    "currency": "USD",
    "points": True,
    "headings": {
        "1100:@state": "Missouri state income tax withholding (annualised MO Withholding Formula 2026)",
    },
    "families": FAMILIES,
    "secondary_source": {
        "route": 3,
        "url": SOURCE_URL,
        "snapshot": "943ce02894aefe7bdc2bf4cf08fe6428266607ee95a5f1816a1fbffa103b0777",
        "note": (
            "Missouri DOR 2026 Missouri Withholding Tax Formula PDF (dor.mo.gov/forms/Withholding%20Formula_2026.pdf, "
            "pp. 12-13): standard deduction Single/Married-spouse-works/MFS $16,100, Married-spouse-does-not-work "
            "$32,200, Head of Household $24,150; 8-bracket annual percentage table (0% to 4.70% over $9,436)."
        ),
    },
}

INPUTS = {
    "Annual gross wages (USD)": "wages",
    "Filing status": "single ($16,100 std ded), married spouse works ($16,100), married spouse not working ($32,200), head of household ($24,150)",
}

BRACKETS = [
    (1348.0, 0.00),
    (2696.0, 0.02),
    (4044.0, 0.025),
    (5392.0, 0.03),
    (6740.0, 0.035),
    (8088.0, 0.04),
    (9436.0, 0.045),
    (None, 0.047),
]


def _std_ded(case):
    if case.get("married"):
        sp = case.get("spouse") or {}
        sp_w = sp.get("wages") or 0
        return 16100.0 if sp_w > 0 else 32200.0
    if case.get("children"):
        return 24150.0
    return 16100.0


def _compute(wages, case):
    taxable = max(0.0, wages - _std_ded(case))
    raw_tax = F.brackets(taxable, BRACKETS)
    return {"1100:@state": float(round(raw_tax))}


def points():
    pts = []
    grids = [
        ("single", {"age": 40, "household": {"state": "MO"}}, [16100, 18000, 22000, 35000, 60000, 120000]),
        (
            "married_spouse_not_working",
            {"age": 40, "married": True, "spouse": {"age": 40, "wages": 0}, "household": {"state": "MO"}},
            [30000, 35000, 45000, 80000, 120000],
        ),
        (
            "married_spouse_works",
            {"age": 40, "married": True, "spouse": {"age": 40, "wages": 30000}, "household": {"state": "MO"}},
            [18000, 35000, 60000, 100000],
        ),
        (
            "head_of_household",
            {"age": 40, "children": [8], "household": {"state": "MO"}},
            [24150, 30000, 40000, 75000],
        ),
    ]
    edges = [16100, 17448, 24150, 25498, 32200, 33548]
    for fam_name, base_case, wages_list in grids:
        for w in wages_list:
            case = dict(base_case)
            case["wages"] = w
            outs = _compute(w, base_case)
            pts.append(F.pt(fam_name, case, w, outs, edges=edges))
    return F.number(pts)


run = F.runner(ID, points, raw_name="source.pdf")
