"""United States (Hawaii): Department of Taxation 2025 Tax Tables and Schedules.
URL: https://tax.hawaii.gov/forms/d_25table-on/
Source HTML: https://tax.hawaii.gov/forms/d_25table-on/
Fixed-point adapter. Source saved once: raw/US_taxd25table/source.txt.
Published 2025 Tax Table for Hawaii taxable income less than $100,000 (Form N-11 line 26 / Form N-15 line 43),
and Tax Rate Schedules I (Single, Married Filing Separate) and II (Married Filing Jointly)
for taxable income $100,000 or more.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_taxd25table'
URL = 'https://tax.hawaii.gov/forms/d_25table-on/'

EDGES = sorted(list(set([
    9600, 14400, 19200, 24000, 28800, 36000, 38400, 48000, 72000, 96000,
    100000, 125000, 175000, 225000, 250000, 275000, 325000, 350000, 450000, 550000, 650000
])))

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Hawaii individual income tax table and schedules (Form N-11 / N-15)',
    'tax_year': '2025',
    'model_year': 2025,
    'kind': 'table',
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
    'range': [1000, 800000],
    'step': 50,
    'edges': EDGES,
    'note': 'Official Hawaii 2025 Tax Tables (<$100k) and Schedules I and II (>= $100k).',
}

INPUTS = {
    'Hawaii taxable income': 'wages (taxable income on Form N-11 line 26 / N-15 line 43)',
}

def calc_sched_single(inc):
    if inc <= 9600:
        return inc * 0.014
    elif inc <= 14400:
        return 134.0 + (inc - 9600) * 0.032
    elif inc <= 19200:
        return 288.0 + (inc - 14400) * 0.055
    elif inc <= 24000:
        return 552.0 + (inc - 19200) * 0.064
    elif inc <= 36000:
        return 859.0 + (inc - 24000) * 0.068
    elif inc <= 48000:
        return 1675.0 + (inc - 36000) * 0.072
    elif inc <= 125000:
        return 2539.0 + (inc - 48000) * 0.076
    elif inc <= 175000:
        return 8391.0 + (inc - 125000) * 0.079
    elif inc <= 225000:
        return 12341.0 + (inc - 175000) * 0.0825
    elif inc <= 275000:
        return 16466.0 + (inc - 225000) * 0.09
    elif inc <= 325000:
        return 20966.0 + (inc - 275000) * 0.10
    else:
        return 25966.0 + (inc - 325000) * 0.11

def calc_sched_mfj(inc):
    if inc <= 19200:
        return inc * 0.014
    elif inc <= 28800:
        return 269.0 + (inc - 19200) * 0.032
    elif inc <= 38400:
        return 576.0 + (inc - 28800) * 0.055
    elif inc <= 48000:
        return 1104.0 + (inc - 38400) * 0.064
    elif inc <= 72000:
        return 1718.0 + (inc - 48000) * 0.068
    elif inc <= 96000:
        return 3350.0 + (inc - 72000) * 0.072
    elif inc <= 250000:
        return 5078.0 + (inc - 96000) * 0.076
    elif inc <= 350000:
        return 16782.0 + (inc - 250000) * 0.079
    elif inc <= 450000:
        return 24682.0 + (inc - 350000) * 0.0825
    elif inc <= 550000:
        return 32932.0 + (inc - 450000) * 0.09
    elif inc <= 650000:
        return 41932.0 + (inc - 550000) * 0.10
    else:
        return 51932.0 + (inc - 650000) * 0.11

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
    5000, 12000, 16000, 22000, 30000, 42000, 80000, 95000,
    100000, 120000, 150000, 200000, 250000, 300000, 400000, 500000, 700000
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
