"""United States (South Carolina): Department of Revenue 2025 Individual Income Tax Tables (SC1040TT).
URL: https://dor.sc.gov/sites/dor/files/forms/SC1040TT_2025.pdf
Fixed-point adapter. Source saved once: raw/US_dorsc1040tt28/source.txt.
Published 2025 Tax Table for taxable income under $100,000, and Tax Rate Schedule (6.0% minus $642) for
taxable income $100,000 or more, applicable regardless of filing status under SC Code Ann. Section 12-6-510
as amended by Act 236 (S.1087, Comprehensive Tax Cut Act of 2022).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_dorsc1040tt28'
URL = 'https://dor.sc.gov/sites/dor/files/forms/SC1040TT_2025.pdf'

META = {
    'id': ID,
    'country': 'US',
    'tax': 'South Carolina individual income tax table (SC1040TT)',
    'tax_year': '2025',
    'model_year': 2025,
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
    'edges': [3570, 17860, 100000],
    'note': 'Official South Carolina 2025 Tax Tables and Rate Schedule (Form SC1040TT, revised 6/17/25).',
}

INPUTS = {
    'taxable income': 'wages (taxable income subject to tax on SC1040 line 5)',
}

EDGES = [3570, 17860, 100000]

# Selected representative income levels across table brackets and rate schedule
INCOMES = [
    1025, 2025, 3025, 3575, 3625, 4025, 5025, 6025, 7050, 8050, 9050, 10050,
    12050, 15050, 17850, 17950, 20050, 30050, 50050, 70050, 99050, 101000,
]

# Table bracket values from SC1040TT 2025
TAX_MAP = {
    1025: 0,
    2025: 0,
    3025: 0,
    3575: 0,
    3625: 2,
    4025: 14,
    5025: 44,
    6025: 74,
    7050: 105,
    8050: 135,
    9050: 165,
    10050: 195,
    12050: 255,
    15050: 345,
    17850: 429,
    17950: 435,
    20050: 561,
    30050: 1161,
    50050: 2361,
    70050: 3561,
    99050: 5301,
    101000: 5418,
}


def lookup_tax(inc):
    if inc in TAX_MAP:
        return TAX_MAP[inc]
    if inc < 3570:
        return 0
    if inc >= 100000:
        return round(inc * 0.06 - 642)
    if inc <= 17860:
        return round((inc - 3570) * 0.03)
    return round(inc * 0.06 - 642)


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
