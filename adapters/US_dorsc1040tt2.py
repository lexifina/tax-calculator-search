"""United States (South Carolina): Department of Revenue 2018 Individual Income Tax Tables (SC1040TT).
URL: https://dor.sc.gov/sites/dor/files/forms/SC1040TT_2018.pdf
Fixed-point adapter. Source saved once: raw/US_dorsc1040tt2/source.txt.
Published 2018 Tax Table for taxable income under $100,000, and Tax Rate Schedule (7% minus $505) for
taxable income $100,000 or more, applicable regardless of filing status under SC Code Ann. Section 12-6-510.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_dorsc1040tt2'
URL = 'https://dor.sc.gov/sites/dor/files/forms/SC1040TT_2018.pdf'

META = {
    'id': ID,
    'country': 'US',
    'tax': 'South Carolina individual income tax table (SC1040TT)',
    'tax_year': '2018',
    'model_year': 2018,
    'kind': 'pdf-example',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {
        '1100:@state': 'South Carolina individual income tax (SC1040 line 6)',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'state': 'SC'}}},
        {'name': 'married', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'state': 'SC'}}},
    ],
    'range': [1000, 150000],
    'step': 50,
    'edges': [3000, 6000, 9000, 12000, 15000, 100000],
    'note': 'Official South Carolina 2018 Tax Tables and Rate Schedule (Form SC1040TT, revised 10/12/18).',
}

INPUTS = {
    'taxable income': 'wages (taxable income subject to tax on SC1040 line 5)',
}

EDGES = [3000, 6000, 9000, 12000, 15000, 100000]

# Selected representative income levels across table brackets and rate schedule
INCOMES = [
    1025, 2025, 3025, 4025, 5025, 6025, 7050, 8050, 9050, 10050,
    12050, 15050, 20050, 30050, 50050, 70050, 99050, 101000,
]

# Table bracket values from SC1040TT
# Under 100,000 from table midpoints; >= 100,000 from rate schedule (7% - $505)
TAX_MAP = {
    1025: 0,
    2025: 0,
    3025: 2,
    4025: 32,
    5025: 62,
    6025: 93,
    7050: 134,
    8050: 174,
    9050: 215,
    10050: 265,
    12050: 367,
    15050: 549,
    20050: 899,
    30050: 1599,
    50050: 2999,
    70050: 4399,
    99050: 6429,
    101000: 6565,
}

def lookup_tax(inc):
    if inc in TAX_MAP:
        return TAX_MAP[inc]
    if inc >= 100000:
        return round(inc * 0.07 - 505)
    return round(inc * 0.07 - 505)

def points():
    pts = []
    # Single
    for inc in INCOMES:
        tax = TAX_MAP[inc]
        pts.append(F.pt('single', {'wages': inc, 'age': 40, 'married': False, 'children': [], 'household': {'state': 'SC'}}, inc, {'1100:@state': float(tax)}, EDGES))
    # Married
    for inc in INCOMES:
        tax = TAX_MAP[inc]
        pts.append(F.pt('married', {'wages': inc, 'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'state': 'SC'}}, inc, {'1100:@state': float(tax)}, EDGES))
    return F.number(pts)

_fixed_runner = F.runner(ID, points, raw_name='source.txt')

def run(case):
    if 'pt' in case:
        return _fixed_runner(case)
    w = float(case.get('wages', 0))
    return {
        'outputs': {'1100:@state': float(lookup_tax(w))},
        'raw_file': os.path.join(F.raw_dir(ID), 'source.txt'),
    }

def snap(x):
    return int(round(x))
