"""United States (Massachusetts): DOR Guide 'Withholding Taxes on Wages' (Updated April 23, 2026).
Official URL: https://www.mass.gov/guides/withholding-taxes-on-wages
Archived copy (official page, copy of 2026-05-24):
  https://www.mass.gov/guides/withholding-taxes-on-wages
Fixed-point adapter from the official 2026 MA DOR percentage withholding formula:
  Exemption = $1,000 * n + $3,400 ($4,400 for n=1 single; $8,400 for n=5 married claiming spouse)
  FICA deduction = min($2,000, round(wages * 0.0765, 2))
  Annual withholding tax = round(max(0, wages - FICA - Exemption) * 0.05, 2)  (5.0% rate below surtax threshold)
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_fsmassgov0'
ORIG_URL = 'https://www.mass.gov/guides/withholding-taxes-on-wages'
ARCHIVE_URL = 'https://www.mass.gov/guides/withholding-taxes-on-wages'
HEADING = '1100:@state'

META = {
    'id': ID,
    'country': 'US',
    'url': ORIG_URL,
    'source_url': ARCHIVE_URL,
    'tax': 'Massachusetts state income tax withholding (DOR Guide, 2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'headings': {
        HEADING: 'Massachusetts state income tax withholding (2026, 5.0% formula)',
    },
    'families': [
        {
            'name': 'single',
            'income_key': 'wages',
            'case': {'wages': 0, 'age': 40, 'married': False, 'children': [], 'household': {'usState': 'MA'}},
        },
        {
            'name': 'married_one_earner',
            'income_key': 'wages',
            'case': {'wages': 0, 'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'MA'}},
        },
    ],
}

GRID = [5000, 10000, 15000, 20000, 26144, 30000, 40000, 50000, 75000, 100000, 150000, 250000, 500000]


def ma_withholding(wages, exemptions):
    fica = min(2000.0, round(wages * 0.0765, 2))
    ex = 1000.0 * exemptions + 3400.0
    return round(max(0.0, wages - fica - ex) * 0.05, 2)


def points(year=2026):
    pts = []
    for inc in GRID:
        c_s = {'wages': inc, 'age': 40, 'married': False, 'children': [], 'household': {'usState': 'MA'}}
        pts.append(F.pt('single', c_s, inc, {HEADING: ma_withholding(inc, 1)}, [],
                        note=f'MA DOR 2026 guide formula, n=1 ($4,400 ex, FICA cap $2,000, 5.0%)'))
        c_m = {'wages': inc, 'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'MA'}}
        pts.append(F.pt('married_one_earner', c_m, inc, {HEADING: ma_withholding(inc, 5)}, [],
                        note=f'MA DOR 2026 guide formula, n=5 ($8,400 ex, FICA cap $2,000, 5.0%)'))
    return F.number(pts)


run = F.runner(ID, points, raw_name='ma_guide_2026.txt')
