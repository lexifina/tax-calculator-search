"""United States (Vermont): Department of Taxes 2025 Vermont Tax Tables.
URL: https://tax.vermont.gov/sites/tax/files/documents/VermontTaxTables-2025.pdf
Fixed-point adapter. Source saved once: raw/US_taxvermonttax/source.txt.
Published 2025 Tax Tables for taxable income under $75,000 for Single, Married Filing Jointly,
Married Filing Separately, and Head of Household.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_taxvermonttax'
URL = 'https://tax.vermont.gov/sites/tax/files/documents/VermontTaxTables-2025.pdf'

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Vermont personal income tax tables',
    'tax_year': '2025',
    'model_year': 2025,
    'kind': 'pdf-example',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {
        '1100:@state': 'Vermont personal income tax (Form IN-111)',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'state': 'VT'}}},
        {'name': 'married', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'state': 'VT'}}},
    ],
    'range': [500, 74900],
    'step': 100,
    'edges': [1000, 5000, 10000, 20000, 30000, 40000, 50000, 60000, 70000],
    'note': 'Official Vermont 2025 Tax Tables for taxable income up to $75,000.',
}

INPUTS = {
    'taxable income': 'wages (taxable income subject to Vermont tax)',
}

EDGES = [1000, 5000, 10000, 20000, 30000, 40000, 50000, 60000, 70000]

# Representative sample points across the table
INCOMES = [
    550, 1050, 3050, 5050, 8050, 10050, 15050, 20050, 25050, 30050,
    35050, 40050, 45050, 50050, 55050, 60050, 65050, 70050, 74950
]

TABLE_SINGLE = {}
TABLE_JOINT = {}

def _init_table():
    global TABLE_SINGLE, TABLE_JOINT
    if TABLE_SINGLE:
        return
    src = os.path.join(F.raw_dir(ID), 'source.txt')
    if not os.path.exists(src):
        return
    pattern = re.compile(r'([0-9]{1,3}(?:,[0-9]{3})*)\s+([0-9]{1,3}(?:,[0-9]{3})*)\s+([0-9]+)\s+([0-9]+)\s+([0-9]+)\s+([0-9]+)')
    with open(src, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            for m in pattern.finditer(line):
                low = int(m.group(1).replace(',', ''))
                high = int(m.group(2).replace(',', ''))
                single = int(m.group(3))
                joint = int(m.group(4))
                if high - low == 100:
                    TABLE_SINGLE[(low, high)] = single
                    TABLE_JOINT[(low, high)] = joint

_init_table()

def lookup_tax(inc, married=False):
    _init_table()
    table = TABLE_JOINT if married else TABLE_SINGLE
    if inc < 0:
        return 0
    if inc >= 75000:
        inc = 74999
    # Brackets are 0-100, 100-200, etc.
    bracket_idx = int(inc // 100) * 100
    low = bracket_idx
    high = bracket_idx + 100
    return table.get((low, high), 0)

def points():
    _init_table()
    pts = []
    # Single
    for inc in INCOMES:
        tax = lookup_tax(inc, married=False)
        pts.append(F.pt('single', {'wages': inc, 'age': 40, 'married': False, 'children': [], 'household': {'state': 'VT'}}, inc, {'1100:@state': float(tax)}, EDGES))
    # Married
    for inc in INCOMES:
        tax = lookup_tax(inc, married=True)
        pts.append(F.pt('married', {'wages': inc, 'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'state': 'VT'}}, inc, {'1100:@state': float(tax)}, EDGES))
    return F.number(pts)

_fixed_runner = F.runner(ID, points, raw_name='source.txt')

def run(case):
    if 'pt' in case:
        return _fixed_runner(case)
    w = float(case.get('wages', 0))
    m = bool(case.get('married', False))
    return {
        'outputs': {'1100:@state': float(lookup_tax(w, married=m))},
        'raw_file': os.path.join(F.raw_dir(ID), 'source.txt'),
    }

def snap(x):
    return int(round(x))
