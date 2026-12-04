"""Saint Vincent and the Grenadines: IRD PAYE Tax Tables (Code 245, eff. Jan 1, 2024; current in Oct 2026).
Official URL: https://ird.gov.vc/images/pdf/tax-tables-2024.pdf
Archived copy (official page, copy of 2026-10-12):
  https://ird.gov.vc/images/pdf/tax-tables-2024.pdf
Fixed-point adapter from exact printed Monthly PAYE Table rows (Code 245, standard deduction EC$25,000),
annualized x 12.
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'VC_paye_tables'
ORIG_URL = 'https://ird.gov.vc/images/pdf/tax-tables-2024.pdf'
ARCHIVE_URL = 'https://ird.gov.vc/images/pdf/tax-tables-2024.pdf'
HEADING = '1100'

META = {
    'id': ID,
    'country': 'VC',
    'url': ORIG_URL,
    'source_url': ARCHIVE_URL,
    'tax': 'PAYE individual income tax (IRD Code 245 monthly table, annualized)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'XCD',
    'headings': {
        HEADING: 'PAYE individual income tax (Code 245 monthly table, annualized)',
    },
    'families': [
        {
            'name': 'single',
            'income_key': 'wages',
            'case': {'wages': 0, 'age': 40, 'married': False, 'children': []},
        },
    ],
}

# Exact printed IRD Monthly PAYE Table rows (Code 245, Pages 1-11): (monthly_salary_xcd, monthly_tax_xcd)
MONTHLY_ROWS = [
    (2100, 1.67),
    (2125, 4.17),
    (2360, 27.67),
    (2385, 30.17),
    (2610, 63.67),
    (2635, 68.67),
    (2860, 113.67),
    (2885, 118.67),
    (3410, 263.13),
    (3660, 333.13),
    (3910, 403.13),
    (4160, 473.13),
    (4410, 543.13),
    (7260, 1341.13),
    (7510, 1411.13),
    (7760, 1481.13),
    (8010, 1551.13),
    (9660, 2013.13),
    (9910, 2083.13),
    (10160, 2153.13),
    (10410, 2223.13),
    (10660, 2293.13),
    (13510, 3091.13),
    (14010, 3231.13),
    (14510, 3371.13),
    (14835, 3462.13),
    (15835, 3742.13),
]


def points(year=2026):
    pts = []
    for m_sal, m_tax in MONTHLY_ROWS:
        ann_wages = m_sal * 12
        ann_tax = round(m_tax * 12, 2)
        c = {'wages': ann_wages, 'age': 40, 'married': False, 'children': []}
        pts.append(F.pt('single', c, ann_wages, {HEADING: ann_tax}, [],
                        note=f'IRD Code 245 monthly EC${m_sal} -> EC${m_tax:.2f}/mo x 12'))
    return F.number(pts)


run = F.runner(ID, points, raw_name='vc_paye_2024_2026.txt')
