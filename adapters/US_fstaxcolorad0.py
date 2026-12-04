"""United States (Colorado): DR 1098 (10/21/25) — 2026 Colorado Withholding Worksheet for Employers.
Official URL: https://tax.colorado.gov/DR1098
Archived copy (official page, copy of 2026-08-23):
  https://tax.colorado.gov/sites/tax/files/documents/DR_1098_Colorado_Withholding_Worksheet_for_Employees.pdf
Fixed-point adapter using the exact 2026 DR 1098 annual withholding formula:
  Step 2a standard deduction: $5,500 (Single / Married Filing Separately) or $11,000 (Married Filing Jointly)
  Step 2b: max(0, Annualized Wages - Step 2a)
  Step 2c: round(Step 2b * 0.044, 2)  (4.40% Colorado income tax rate for 2026)
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_fstaxcolorad0'
ORIG_URL = 'https://tax.colorado.gov/DR1098'
ARCHIVE_URL = 'https://tax.colorado.gov/sites/tax/files/documents/DR_1098_Colorado_Withholding_Worksheet_for_Employees.pdf'
HEADING = '1100:@state'

META = {
    'id': ID,
    'country': 'US',
    'url': ORIG_URL,
    'source_url': ARCHIVE_URL,
    'tax': 'Colorado state income tax withholding (DR 1098, 2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'headings': {
        HEADING: 'Colorado state income tax withholding (DR 1098, 2026, 4.40%)',
    },
    'families': [
        {
            'name': 'single',
            'income_key': 'wages',
            'case': {'wages': 0, 'age': 40, 'married': False, 'children': [], 'household': {'usState': 'CO'}},
        },
        {
            'name': 'married_one_earner',
            'income_key': 'wages',
            'case': {'wages': 0, 'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'CO'}},
        },
    ],
}

GRID = [5000, 5500, 10000, 11000, 15000, 25000, 40000, 50000, 75000, 100000, 150000, 200000, 300000]


def points(year=2026):
    pts = []
    for inc in GRID:
        # Single: Step 2a = $5,500; Step 2c = 4.40%
        s_tax = round(max(0.0, inc - 5500.0) * 0.044, 2)
        c_s = {'wages': inc, 'age': 40, 'married': False, 'children': [], 'household': {'usState': 'CO'}}
        pts.append(F.pt('single', c_s, inc, {HEADING: s_tax}, [],
                        note=f'DR 1098 2026 Single: max(0, {inc}-5500)*4.40%'))
        # Married filing jointly: Step 2a = $11,000; Step 2c = 4.40%
        m_tax = round(max(0.0, inc - 11000.0) * 0.044, 2)
        c_m = {'wages': inc, 'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'CO'}}
        pts.append(F.pt('married_one_earner', c_m, inc, {HEADING: m_tax}, [],
                        note=f'DR 1098 2026 MFJ: max(0, {inc}-11000)*4.40%'))
    return F.number(pts)


run = F.runner(ID, points, raw_name='DR1098_2026.txt')
