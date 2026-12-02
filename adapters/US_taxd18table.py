"""United States (Hawaii): Department of Taxation 2018 Tax Tables and Schedules.
URL: https://tax.hawaii.gov/forms/d_18table-on/
Source PDF: https://files.hawaii.gov/tax/forms/2018/18table-on.pdf
Fixed-point adapter. Source saved once: raw/US_taxd18table/source.txt.
Published 2018 Tax Table for Hawaii taxable income less than $100,000 (Form N-11 line 27 / Form N-15 line 44),
and Tax Rate Schedules I (Single, Married Filing Separate) and II (Married Filing Jointly)
for taxable income $100,000 or more.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_taxd18table'
URL = 'https://tax.hawaii.gov/forms/d_18table-on/'

EDGES = [2400, 4800, 9600, 14400, 19200, 24000, 36000, 48000, 72000, 96000, 100000, 150000, 175000, 200000, 300000, 350000, 400000]

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Hawaii individual income tax table and schedules (Form N-11 / N-15)',
    'tax_year': '2018',
    'model_year': 2018,
    'kind': 'pdf-example',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {
        '1100:@state': 'Hawaii individual income tax',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'state': 'HI'}}},
        {'name': 'married', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'state': 'HI'}}},
    ],
    'range': [1000, 500000],
    'step': 50,
    'edges': EDGES,
    'note': 'Official Hawaii 2018 Tax Tables (<$100k) and Schedules I and II (>= $100k).',
}

INPUTS = {
    'Hawaii taxable income': 'wages (taxable income on Form N-11 line 27 / N-15 line 44)',
}

def calc_sched_single(inc):
    if inc <= 2400:
        return inc * 0.014
    elif inc <= 4800:
        return 34.0 + (inc - 2400) * 0.032
    elif inc <= 9600:
        return 110.0 + (inc - 4800) * 0.055
    elif inc <= 14400:
        return 374.0 + (inc - 9600) * 0.064
    elif inc <= 19200:
        return 682.0 + (inc - 14400) * 0.068
    elif inc <= 24000:
        return 1008.0 + (inc - 19200) * 0.072
    elif inc <= 36000:
        return 1354.0 + (inc - 24000) * 0.076
    elif inc <= 48000:
        return 2266.0 + (inc - 36000) * 0.079
    elif inc <= 150000:
        return 3214.0 + (inc - 48000) * 0.0825
    elif inc <= 175000:
        return 11629.0 + (inc - 150000) * 0.09
    elif inc <= 200000:
        return 13879.0 + (inc - 175000) * 0.10
    else:
        return 16379.0 + (inc - 200000) * 0.11

def calc_sched_mfj(inc):
    if inc <= 4800:
        return inc * 0.014
    elif inc <= 9600:
        return 67.0 + (inc - 4800) * 0.032
    elif inc <= 19200:
        return 221.0 + (inc - 9600) * 0.055
    elif inc <= 28800:
        return 749.0 + (inc - 19200) * 0.064
    elif inc <= 38400:
        return 1363.0 + (inc - 28800) * 0.068
    elif inc <= 48000:
        return 2016.0 + (inc - 38400) * 0.072
    elif inc <= 72000:
        return 2707.0 + (inc - 48000) * 0.076
    elif inc <= 96000:
        return 4531.0 + (inc - 72000) * 0.079
    elif inc <= 300000:
        return 6427.0 + (inc - 96000) * 0.0825
    elif inc <= 350000:
        return 23257.0 + (inc - 300000) * 0.09
    elif inc <= 400000:
        return 27757.0 + (inc - 350000) * 0.10
    else:
        return 32757.0 + (inc - 400000) * 0.11

def calc_single(inc):
    if inc < 100000:
        mid = (int(inc // 50) * 50) + 25
        return round(calc_sched_single(mid))
    else:
        return round(calc_sched_single(inc))

def calc_mfj(inc):
    if inc < 100000:
        mid = (int(inc // 50) * 50) + 25
        return round(calc_sched_mfj(mid))
    else:
        return round(calc_sched_mfj(inc))

INCOMES = [
    1500, 3000, 6000, 12000, 18000, 23250, 30000, 42000, 55000, 70000,
    85000, 95000, 100000, 120000, 160000, 180000, 220000, 320000, 380000, 450000
]

def points():
    pts = []
    # Single
    for inc in INCOMES:
        tax = calc_single(inc)
        pts.append(F.pt('single', {'wages': inc, 'age': 40, 'married': False, 'children': [], 'household': {'state': 'HI'}}, inc, {'1100:@state': float(tax)}, EDGES))
    # Married
    for inc in INCOMES:
        tax = calc_mfj(inc)
        pts.append(F.pt('married', {'wages': inc, 'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'state': 'HI'}}, inc, {'1100:@state': float(tax)}, EDGES))
    return F.number(pts)

_fixed_runner = F.runner(ID, points, raw_name='source.txt')

def run(case):
    if 'pt' in case:
        return _fixed_runner(case)
    inc = float(case.get('wages', 0))
    married = case.get('married', False)
    tax = calc_mfj(inc) if married else calc_single(inc)
    return {
        'outputs': {'1100:@state': float(tax)},
        'raw_file': os.path.join(F.raw_dir(ID), 'source.txt'),
    }

def snap(x):
    return int(round(x))
