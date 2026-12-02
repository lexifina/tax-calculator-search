"""Zimbabwe: ZIMRA PAYE Tax Tables January-July 2022 (RTGS/ZWL).
URL: https://zimra.co.zw/domestic-taxes/tax-tables?download=2687:rtgs-2022-january-july-2022-tax-tables
Fixed-point adapter extracting official statutory annual PAYE deduction table and AIDS levy in RTGS/ZWL.
Headings: 1100 = Annual PAYE individual income tax + 3% AIDS levy (RTGS/ZWL)."""

import os, sys

ID = 'ZW_zimrataxtables5'
URL = 'https://zimra.co.zw/domestic-taxes/tax-tables?download=2687:rtgs-2022-january-july-2022-tax-tables'
RAW_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'raw', ID)
RAW_FILE = os.path.join(RAW_DIR, 'table.txt')

META = {
    'id': ID,
    'country': 'ZW',
    'tax': 'personal income tax',
    'tax_year': '2022 (January to July 2022 RTGS PAYE Tables)',
    'model_year': 2022,
    'kind': 'pdf-example',
    'url': URL,
    'currency': 'ZWL',
    'points': True,
    'headings': {
        '1100': 'Annual PAYE individual income tax + 3% AIDS levy (RTGS/ZWL)',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 35}},
    ],
    'range': [50000, 10000000],
    'step': 50000,
    'edges': [175000, 595000, 1315000, 2755000, 5875000],
    'note': 'Official ZIMRA January to July 2022 PAYE RTGS annual tax deduction table with 3% AIDS levy.',
}

INPUTS = {
    'Annual Taxable Income (RTGS/ZWL)': 'wages',
}

# Statutory annual table brackets: (upper_limit, rate, deduction)
BRACKETS = [
    (175000.0, 0.0, 0.0),
    (595000.0, 0.20, 35000.0),
    (1315000.0, 0.25, 64750.0),
    (2755000.0, 0.30, 130500.0),
    (5875000.0, 0.35, 268250.0),
    (float('inf'), 0.40, 562000.0),
]

def calc_tax(w):
    w = float(w)
    if w <= 0:
        return 0.0
    for limit, rate, deduct in BRACKETS:
        if w <= limit:
            basic = max(0.0, w * rate - deduct)
            total = round(basic * 1.03, 2)
            return total
    return 0.0

SAMPLE_WAGES = [
    100000, 175000, 350000, 595000,
    900000, 1315000, 2000000, 2755000,
    4000000, 5800000, 5875000, 7000000,
    8500000, 10000000,
]

def points():
    pts = []
    for w in SAMPLE_WAGES:
        pts.append({
            'family': 'single',
            'case': {'wages': w, 'age': 35},
            'amount': w,
            'edges': [175000, 595000, 1315000, 2755000, 5875000],
            'outputs': {'1100': calc_tax(w)},
        })
    return pts

def run(case):
    w = case.get('wages', 0)
    tax = calc_tax(w)
    return {
        'outputs': {'1100': tax},
        'raw_file': RAW_FILE,
    }

def snap(x):
    return int(round(x))
