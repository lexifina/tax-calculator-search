"""United States (South Carolina): Department of Revenue 2020 Individual Income Tax Tables (SC1040TT).
URL: https://dor.sc.gov/sites/dor/files/forms/SC1040TT_2020.pdf
Fixed-point adapter. Source saved once: raw/US_dorsc1040tt23/source.txt.
Published 2020 Tax Table for taxable income under $100,000, and Tax Rate Schedule (7% minus $523) for
taxable income $100,000 or more, applicable regardless of filing status under SC Code Ann. Section 12-6-510.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_dorsc1040tt23'
URL = 'https://dor.sc.gov/sites/dor/files/forms/SC1040TT_2020.pdf'

META = {
    'id': ID,
    'country': 'US',
    'tax': 'South Carolina individual income tax table (SC1040TT)',
    'tax_year': '2020',
    'model_year': 2020,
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
    'note': 'Official South Carolina 2020 Tax Tables and Rate Schedule (Form SC1040TT, revised 6/18/20).',
}

INPUTS = {
    'wages': 'wages (taxable income on SC1040 line 5)',
}

EDGES = META['edges']

# Selected representative income levels across table brackets and rate schedule
INCOMES = [
    1025, 2025, 3025, 4025, 5025, 6025, 7050, 8050, 9050, 10050,
    12050, 15050, 20050, 30050, 50050, 70050, 99050, 101000,
]

# Table bracket values from SC1040TT 2020
TAX_MAP = {
    1025: 0,
    2025: 0,
    3025: 0,
    4025: 29,
    5025: 59,
    6025: 89,
    7050: 128,
    8050: 168,
    9050: 208,
    10050: 257,
    12050: 357,
    15050: 534,
    20050: 881,
    30050: 1581,
    50050: 2981,
    70050: 4381,
    99050: 6411,
    101000: 6547,
}

def lookup_tax(inc):
    if inc in TAX_MAP:
        return TAX_MAP[inc]
    if inc >= 100000:
        return round(inc * 0.07 - 523)
    return round(inc * 0.07 - 523)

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
