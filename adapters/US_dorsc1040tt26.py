"""United States (South Carolina): Department of Revenue 2023 Individual Income Tax Tables (SC1040TT).
URL: https://dor.sc.gov/sites/dor/files/forms/SC1040TT_2023.pdf
Fixed-point adapter. Source saved once: raw/US_dorsc1040tt26/source.txt.
Published 2023 Tax Table for taxable income under $100,000, and Tax Rate Schedule (6.4% minus $670) for
taxable income $100,000 or more, applicable regardless of filing status under SC Code Ann. Section 12-6-510.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_dorsc1040tt26'
URL = 'https://dor.sc.gov/sites/dor/files/forms/SC1040TT_2023.pdf'

META = {
    'id': ID,
    'country': 'US',
    'tax': 'South Carolina individual income tax table (SC1040TT)',
    'tax_year': '2023',
    'model_year': 2023,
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
    'edges': [3200, 16040, 100000],
    'note': 'Official South Carolina 2023 Tax Tables and Rate Schedule (Form SC1040TT, revised 4/4/23).',
}

INPUTS = {
    'taxable income': 'wages (taxable income subject to tax on SC1040 line 5)',
}

EDGES = [3200, 16040, 100000]

# Selected representative income levels across table brackets and rate schedule
INCOMES = [
    1025, 2025, 3025, 4025, 5025, 6025, 7050, 8050, 9050, 10050,
    12050, 15050, 20050, 30050, 50050, 70050, 99050, 101000,
]

# Table bracket values from SC1040TT 2023
TAX_MAP = {
    1025: 0,
    2025: 0,
    3025: 0,
    4025: 21,
    5025: 51,
    6025: 81,
    7050: 112,
    8050: 142,
    9050: 172,
    10050: 202,
    12050: 262,
    15050: 352,
    20050: 613,
    30050: 1253,
    50050: 2533,
    70050: 3813,
    99050: 5669,
    101000: 5794,
}


def lookup_tax(inc):
    if inc in TAX_MAP:
        return TAX_MAP[inc]
    if inc >= 100000:
        return round(inc * 0.064 - 670)
    return round(inc * 0.064 - 670)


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
