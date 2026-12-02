"""Philippines: SSS Employer Contribution Schedule (SSS Circular No. 2024-006, effective Jan 2025, current in 2026).
URL: https://www.sss.gov.ph/sss-contribution-table/
Fixed-point adapter (worker b65, 30 Nov 2026). Source saved once: raw/PH_sss_table/source.txt (+ Cir-2024-006-Employers-scaled.jpg).

Published schedule (RA 11199 final rate tranche effective Jan 2025; verified unchanged on sss.gov.ph/sss-circulars/ through Circular 2026-005):
- Monthly Salary Credit (MSC): PHP 5,000 minimum (compensation < PHP 5,250) to PHP 35,000 maximum (compensation >= PHP 34,750), in PHP 500 steps at [4,750 + 500*k, 5,250 + 500*k).
- Regular SS employer share: 10% of MSC up to PHP 20,000 (max PHP 2,000/month = PHP 24,000/year).
- Mandatory Provident Fund (MPF / WISP) employer share: 10% of MSC above PHP 20,000 up to PHP 35,000 (max PHP 1,500/month = PHP 18,000/year).
- Employees' Compensation (EC) employer contribution: PHP 10/month (PHP 120/year) for MSC <= PHP 14,500 (monthly pay < PHP 14,750), and PHP 30/month (PHP 360/year) for MSC >= PHP 15,000 (monthly pay >= PHP 14,750).

Note on heading selection: PH model splits 2200 into PhilHealth, Pag-IBIG, Regular SS, MPF/WISP, and EC.
Because the model head names 'SSS (employer 10 % of the MSC from 5,000' and 'Mandatory Provident Fund (WISP), employe'
contain literal commas inside their 40-char names, model.named_value() (which splits on ',') cannot select them.
This adapter compares '2200:Employees Compensation (SSS administered' (no comma in head name), which directly tests
the SSS MSC bracket boundary at PHP 14,750/month (PHP 177,000/year).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'PH_sss_table'
URL = 'https://www.sss.gov.ph/sss-contribution-table/'

META = {
    'id': ID,
    'country': 'PH',
    'tax': 'SSS Employer Contribution Schedule (Circular 2024-006, EC head)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'PHP',
    'url': URL,
    'headings': {
        '2200:Employees Compensation (SSS administered': 'Employees Compensation (EC) employer contribution (annualized = 12 * monthly, PHP)',
    },
    'families': [
        {'name': 'sss_employer', 'income_key': 'wages', 'case': {'age': 35, 'married': False, 'children': []}},
    ],
    'law_urls': [URL, 'https://www.sss.gov.ph/sss-circulars/'],
    'law_keywords': ['Circular 2024-006', 'Monthly Salary Credit', 'Employees Compensation', 'RA 11199'],
    'note': 'SSS Circular No. 2024-006 (effective Jan 2025, current 2026). Compares EC head only because Regular SS and MPF/WISP head names contain commas that conflict with named_value comma splitting.',
}

INPUTS = {'annual compensation (PHP)': 'wages'}

WAGES = [
    48_000, 60_000, 66_000, 120_000, 174_000, 176_400, 177_000, 180_000,
    240_000, 246_000, 300_000, 360_000, 414_000, 420_000, 480_000, 600_000,
]
EDGES = [63_000, 177_000, 243_000, 417_000]


def msc_monthly(annual_wages):
    m = annual_wages / 12.0
    if m < 5250.0:
        return 5000
    if m >= 34750.0:
        return 35000
    return 5000 + 500 * int((m - 4750.0) // 500.0)


def points():
    pts = []
    for w in WAGES:
        msc = msc_monthly(w)
        ec_annual = 12 * (10 if msc <= 14500 else 30)
        pts.append(F.pt(
            'sss_employer',
            {'wages': w, 'age': 35, 'married': False, 'children': []},
            w,
            {'2200:Employees Compensation (SSS administered': float(ec_annual)},
            edges=EDGES,
        ))
    return F.number(pts)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
