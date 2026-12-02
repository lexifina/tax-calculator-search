"""Solomon Islands IRD Weekly PAYE Tax Tables (Personal Tax Exemption $30,080).
Official table: https://www.ird.gov.sb/wp-content/uploads/2025/10/1-Weekly-PAYE-Tax-Tables-Book-Threshold-30_080.pdf

Weekly PAYE withholding tables effective 1 January 2020.
Personal exemption: SBD 30,080 annual (SBD 578.46 / 578.56 weekly).
Statutory Fifth Schedule progressive rates applied above threshold:
  11% on next 15,000 (weekly ~288.46)
  23% on next 15,000 (weekly ~288.46)
  35% on next 30,000 (weekly ~576.92)
  40% on balance above 60,000 above exemption.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'SB_ird1weeklyp'
META = {
    'id': ID,
    'country': 'SB',
    'tax': 'personal income tax',
    'tax_year': '2020-2026',
    'model_year': 2025,
    'kind': 'pdf-example',
    'case_kind': 'household',
    'currency': 'SBD',
    'points': True,
    'url': 'https://www.ird.gov.sb/wp-content/uploads/2025/10/1-Weekly-PAYE-Tax-Tables-Book-Threshold-30_080.pdf',
    'headings': {'1100': 'income tax'},
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': []}},
    ],
}

# (weekly_wage, weekly_tax) extracted directly from the official PDF table
_TABLE_POINTS = [
    (500.0, 0.0),
    (550.0, 0.0),
    (578.56, 0.01),
    (600.0, 2.37),
    (650.0, 7.87),
    (700.0, 13.37),
    (750.0, 18.87),
    (800.0, 24.37),
    (850.0, 29.87),
    (900.0, 39.34),
    (950.0, 50.84),
    (1000.0, 62.34),
    (1100.0, 85.34),
    (1200.0, 113.70),
    (1300.0, 148.70),
    (1400.0, 183.70),
    (1500.0, 218.70),
    (1600.0, 253.70),
    (1700.0, 288.70),
    (1800.0, 327.08),
    (1900.0, 367.08),
    (2000.0, 407.08),
    (2200.0, 487.08),
    (2500.0, 607.08),
    (2800.0, 727.08),
    (3000.0, 807.08),
    (3500.0, 1007.08),
    (4000.0, 1207.08),
    (5000.0, 1607.08),
]

def points():
    pts = []
    base_case = {'age': 40, 'married': False, 'children': []}
    for wk_wage, wk_tax in _TABLE_POINTS:
        ann_wage = round(wk_wage * 52.0, 2)
        ann_tax = round(wk_tax * 52.0, 2)
        pts.append(F.pt(
            'single',
            dict(base_case, wages=ann_wage),
            ann_wage,
            {'1100': ann_tax},
            note=f'Weekly wage {wk_wage} -> weekly tax {wk_tax}'
        ))
    return F.number(pts)

run = F.runner(ID, points, raw_name='doc.pdf')
