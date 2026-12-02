"""United States (North Dakota): Office of State Tax Commissioner 2025 Individual Income Tax Tables and Rate Schedules.
URL: https://www.tax.nd.gov/sites/www/files/documents/forms/individual/2025-iit/tax-tables-2025.pdf
Fixed-point adapter. Source saved once: raw/US_taxtaxtables/source.txt.
Published 2025 Tax Table for taxable income under $100,000 and 2025 Tax Rate Schedules for taxable income
of $100,000 or more (NDCC Section 57-38-30.3).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_taxtaxtables'
URL = 'https://www.tax.nd.gov/sites/www/files/documents/forms/individual/2025-iit/tax-tables-2025.pdf'

META = {
    'id': ID,
    'country': 'US',
    'tax': 'North Dakota individual income tax tables and rate schedules',
    'tax_year': '2025',
    'model_year': 2025,
    'kind': 'pdf-example',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {
        '1100:@state': 'North Dakota individual income tax (Form ND-1 line 20)',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'usState': 'ND'}}},
        {'name': 'married', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'ND'}}},
    ],
    'range': [10000, 500000],
    'step': 1000,
    'edges': [48475, 80975, 100000, 244825, 298075],
    'note': 'Official North Dakota 2025 Individual Income Tax Tables and Rate Schedules (Form ND-1).',
}

INPUTS = {
    'taxable income': 'wages (taxable income from Form ND-1, line 19)',
}

EDGES = [48475, 80975, 100000, 244825, 298075]

INCOMES = [
    20000, 40000, 45000, 48450, 50000, 55000, 60000, 65000, 70000, 75000,
    80000, 85000, 90000, 95000, 99000, 100000, 150000, 200000, 250000, 300000
]

def round_half_up(n):
    return math.floor(n + 0.5)

def calc_single(inc):
    if inc < 100000:
        if inc < 48475:
            return 0
        lo = (int(inc) // 50) * 50
        mid = lo + 25
        if mid <= 48475:
            return 0
        return round_half_up((mid - 48475) * 0.0195)
    else:
        if inc <= 244825:
            return round_half_up((inc - 48475) * 0.0195)
        else:
            return round_half_up(3828.83 + (inc - 244825) * 0.025)

def calc_married(inc):
    if inc < 100000:
        if inc < 80975:
            return 0
        lo = (int(inc) // 50) * 50
        mid = lo + 25
        if mid <= 80975:
            return 0
        return round_half_up((mid - 80975) * 0.0195)
    else:
        if inc <= 298075:
            return round_half_up((inc - 80975) * 0.0195)
        else:
            return round_half_up(4233.45 + (inc - 298075) * 0.025)

def points():
    pts = []
    for inc in INCOMES:
        tax = calc_single(inc)
        pts.append(F.pt('single', {'wages': inc, 'age': 40, 'married': False, 'children': [], 'household': {'usState': 'ND'}}, inc, {'1100:@state': float(tax)}, EDGES))
    for inc in INCOMES:
        tax = calc_married(inc)
        pts.append(F.pt('married', {'wages': inc, 'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'ND'}}, inc, {'1100:@state': float(tax)}, EDGES))
    return F.number(pts)

_fixed_runner = F.runner(ID, points, raw_name='source.txt')

def run(case):
    if 'pt' in case:
        return _fixed_runner(case)
    w = float(case.get('wages', 0))
    married = bool(case.get('married', False))
    tax = calc_married(w) if married else calc_single(w)
    return {
        'outputs': {'1100:@state': float(tax)},
        'raw_file': os.path.join(F.raw_dir(ID), 'source.txt'),
    }

def snap(x):
    return int(round(x))
