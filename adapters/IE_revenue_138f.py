"""Ireland: Universal Social Charge (USC) 2026 standard rates (Revenue TDM Part 42-04-35A).

Official calculator / table source:
  https://www.revenue.ie/en/tax-and-duty-manuals/documents/42/42-04-35a.pdf
  Revenue Tax and Duty Manual Part 42-04-35A ("Document last reviewed September 2026"),
  saved in raw/IE_revenue_138f/doc.txt (and source.txt).
  2026 USC exemption threshold: EUR 13,000.
  2026 USC standard rates (when total income > EUR 13,000):
    - First EUR 12,012 @ 0.5%
    - Next EUR 16,688 (to EUR 28,700) @ 2%
    - Next EUR 41,344 (to EUR 70,044) @ 3%
    - Balance over EUR 70,044 @ 8%
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'IE_revenue_138f'

META = {
    'id': ID,
    'country': 'IE',
    'tax': 'Universal Social Charge (USC)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'EUR',
    'url': 'https://www.revenue.ie/en/tax-and-duty-manuals/documents/42/42-04-35a.pdf',
    'headings': {
        '1100:USC': 'Ireland Universal Social Charge (USC 2026 standard rates)',
    },
    'families': [
        {'name': 'single_paye', 'income_key': 'wages'},
    ],
}

INPUTS = {'kind': 'household', 'wages': 'adult.wages'}

USC_BRACKETS_2026 = [
    (12012, 0.005),
    (28700, 0.02),
    (70044, 0.03),
    (None, 0.08),
]


def usc_2026(wages):
    if wages <= 13000:
        return 0.0
    return round(F.brackets(wages, USC_BRACKETS_2026), 2)


WAGES = [
    10000,
    12012,
    13000,
    13001,
    15000,
    20000,
    28700,
    35000,
    50000,
    70044,
    80000,
    100000,
    150000,
]


def points():
    pts = []
    for w in WAGES:
        case = {'kind': 'household', 'adult': {'wages': w, 'age': 40}}
        pts.append(
            F.pt(
                'single_paye',
                case,
                w,
                {'1100:USC': usc_2026(w)},
                edges=(12012, 13000, 28700, 70044),
            )
        )
    return F.number(pts)


run = F.runner(ID, points, raw_name='doc.txt')
