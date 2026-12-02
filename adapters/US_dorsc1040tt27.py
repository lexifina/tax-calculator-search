"""United States (South Carolina): Department of Revenue 2024 Individual Income Tax Tables (SC1040TT).
URL: https://dor.sc.gov/sites/dor/files/forms/SC1040TT_2024.pdf
Fixed-point adapter. Source saved once: raw/US_dorsc1040tt27/source.txt.
Published 2024 Tax Table for taxable income under $100,000, and Tax Rate Schedule (6.2% minus $659) for
taxable income $100,000 or more, applicable regardless of filing status under SC Code Ann. Section 12-6-510
as amended by Act 236 (S.1087, Comprehensive Tax Cut Act of 2022).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_dorsc1040tt27'
URL = 'https://dor.sc.gov/sites/dor/files/forms/SC1040TT_2024.pdf'

META = {
    'id': ID,
    'country': 'US',
    'tax': 'South Carolina individual income tax table (SC1040TT)',
    'tax_year': '2024',
    'model_year': 2024,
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
    'edges': [3460, 17330, 100000],
    'note': 'Official South Carolina 2024 Tax Tables and Rate Schedule (Form SC1040TT, revised 7/11/24).',
}

INPUTS = {
    'taxable income': 'wages (taxable income subject to tax on SC1040 line 5)',
}

EDGES = [3460, 17330, 100000]

# Selected representative income levels across table brackets and rate schedule
INCOMES = [
    1025, 2025, 3025, 3475, 3525, 4025, 5025, 6025, 7050, 8050, 9050, 10050,
    12050, 15050, 17350, 17450, 20050, 30050, 50050, 70050, 99050, 101000,
]

# Table bracket values from SC1040TT 2024
TAX_MAP = {
    1025: 0,
    2025: 0,
    3025: 0,
    3475: 0,
    3525: 2,
    4025: 17,
    5025: 47,
    6025: 77,
    7050: 108,
    8050: 138,
    9050: 168,
    10050: 198,
    12050: 258,
    15050: 348,
    17350: 417,
    17450: 423,
    20050: 584,
    30050: 1204,
    50050: 2444,
    70050: 3684,
    99050: 5482,
    101000: 5603,
}


def lookup_tax(inc):
    if inc in TAX_MAP:
        return TAX_MAP[inc]
    if inc < 3460:
        return 0
    if inc >= 100000:
        return round(inc * 0.062 - 659)
    if inc <= 17330:
        return round((inc - 3460) * 0.03)
    return round(inc * 0.062 - 659)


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
