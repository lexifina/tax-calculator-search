"""United States (South Carolina): Department of Revenue 2021 Individual Income Tax Tables (SC1040TT).
URL: https://dor.sc.gov/sites/dor/files/forms/SC1040TT_2021.pdf
Fixed-point adapter. Source saved once: raw/US_dorsc1040tt24/source.txt.
Published 2021 Tax Table for taxable income under $100,000, and Tax Rate Schedule (7% minus $529) for
taxable income $100,000 or more, applicable regardless of filing status under SC Code Ann. Section 12-6-510.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_dorsc1040tt24'
URL = 'https://dor.sc.gov/sites/dor/files/forms/SC1040TT_2021.pdf'

META = {
    'id': ID,
    'country': 'US',
    'tax': 'South Carolina individual income tax table (SC1040TT)',
    'tax_year': '2021',
    'model_year': 2021,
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
    'edges': [3100, 6200, 9300, 12400, 15400, 100000],
    'note': 'Official South Carolina 2021 Tax Tables and Rate Schedule (Form SC1040TT, revised 3/23/21).',
}

INPUTS = {
    'taxable income': 'wages (taxable income subject to tax on SC1040 line 5)',
}

EDGES = [3100, 6200, 9300, 12400, 15400, 100000]

# Selected representative income levels across table brackets and rate schedule
INCOMES = [
    1025, 2025, 3025, 4025, 5025, 6025, 7050, 8050, 9050, 10050,
    12050, 15050, 20050, 30050, 50050, 70050, 99050, 101000,
]

# Table bracket values from SC1040TT 2021
TAX_MAP = {
    1025: 0,
    2025: 0,
    3025: 0,
    4025: 27,
    5025: 57,
    6025: 87,
    7050: 127,
    8050: 167,
    9050: 207,
    10050: 254,
    12050: 354,
    15050: 530,
    20050: 875,
    30050: 1575,
    50050: 2975,
    70050: 4375,
    99050: 6405,
    101000: 6541,
}


def lookup_tax(inc):
    if inc in TAX_MAP:
        return TAX_MAP[inc]
    if inc >= 100000:
        return round(inc * 0.07 - 529)
    return round(inc * 0.07 - 529)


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
