"""United States (Kansas): Department of Revenue 2004 Individual Income Tax Tables and Schedules.
URL: https://ksrevenue.gov/pdf/iitables04.pdf
Fixed-point adapter. Source saved once: raw/US_ksrevenueiitables04/source.txt.
Published 2004 Tax Table for Kansas taxable income less than $50,000 (Form K-40 line 7),
and Tax Rate Schedules I (Married Filing Joint) and II (Single, Head of Household, Married Filing Separate)
for taxable income $50,000 or more.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_ksrevenueiitables04'
URL = 'https://ksrevenue.gov/pdf/iitables04.pdf'

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Kansas individual income tax table and schedules (Form K-40)',
    'tax_year': '2004',
    'model_year': 2004,
    'kind': 'pdf-example',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {
        '1100:@state': 'Kansas individual income tax (Form K-40 line 8)',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'state': 'KS'}}},
        {'name': 'married', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'state': 'KS'}}},
    ],
    'range': [1000, 100000],
    'step': 50,
    'edges': [15000, 30000, 50000, 60000],
    'note': 'Official Kansas 2004 Tax Tables and Schedules I and II (Form K-40 line 8).',
}

INPUTS = {
    'Kansas taxable income': 'wages (taxable income on Form K-40 line 7)',
}

EDGES = [15000, 30000, 50000, 60000]

INCOMES = [
    1025, 2025, 5025, 8025, 10025, 12025, 14025, 15025, 18025, 20025,
    25025, 29025, 30025, 35025, 40025, 45025, 49975, 55000, 75000, 100000,
]

def calc_single(inc):
    if inc < 50000:
        base = int(inc // 50) * 50
        mid = base + 25
        if mid < 15000:
            return round(mid * 0.035)
        elif mid < 30000:
            return round(525.0 + (mid - 15000) * 0.0625)
        else:
            return round(1462.50 + (mid - 30000) * 0.0645)
    else:
        return round(1462.50 + (inc - 30000) * 0.0645)

def calc_joint(inc):
    if inc < 50000:
        base = int(inc // 50) * 50
        mid = base + 25
        if mid < 30000:
            return round(mid * 0.035)
        elif mid < 60000:
            return round(1050.0 + (mid - 30000) * 0.0625)
        else:
            return round(2925.0 + (mid - 60000) * 0.0645)
    else:
        if inc < 60000:
            return round(1050.0 + (inc - 30000) * 0.0625)
        else:
            return round(2925.0 + (inc - 60000) * 0.0645)

def points():
    pts = []
    # Single
    for inc in INCOMES:
        tax = calc_single(inc)
        pts.append(F.pt('single', {'wages': inc, 'age': 40, 'married': False, 'children': [], 'household': {'state': 'KS'}}, inc, {'1100:@state': float(tax)}, EDGES))
    # Married
    for inc in INCOMES:
        tax = calc_joint(inc)
        pts.append(F.pt('married', {'wages': inc, 'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'state': 'KS'}}, inc, {'1100:@state': float(tax)}, EDGES))
    return F.number(pts)

_fixed_runner = F.runner(ID, points, raw_name='source.txt')

def run(case):
    if 'pt' in case:
        return _fixed_runner(case)
    inc = float(case.get('wages', 0))
    married = case.get('married', False)
    tax = calc_joint(inc) if married else calc_single(inc)
    return {
        'outputs': {'1100:@state': float(tax)},
        'raw_file': os.path.join(F.raw_dir(ID), 'source.txt'),
    }

def snap(x):
    return int(round(x))
