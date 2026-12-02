"""Zimbabwe: ZIMRA PAYE Tax Tables 2024 (ZiG, 5 April to 31 December 2024).
URL: https://zimra.co.zw/domestic-taxes/tax-tables?download=3877:zig-tax-tables-5-april-to-31-december-2024
Fixed-point adapter extracting official statutory 9-month PAYE deduction table and AIDS levy.
Headings: 1100 = PAYE individual income tax + 3% AIDS levy (ZiG)."""

import os, sys

ID = 'ZW_zimrataxtables13'
URL = 'https://zimra.co.zw/domestic-taxes/tax-tables?download=3877:zig-tax-tables-5-april-to-31-december-2024'
RAW_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'raw', ID)
RAW_FILE = os.path.join(RAW_DIR, 'table.txt')

META = {
    'id': ID,
    'country': 'ZW',
    'tax': 'personal income tax',
    'tax_year': '2024 (ZiG PAYE Tables)',
    'model_year': 2025,
    'kind': 'pdf-example',
    'url': URL,
    'currency': 'ZiG',
    'points': True,
    'headings': {
        '1100': 'PAYE individual income tax + 3% AIDS levy (ZiG)',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 35}},
    ],
    'range': [5000, 1000000],
    'step': 1000,
    'edges': [12204, 36612, 122040, 244080, 366120],
    'note': 'Official ZIMRA 2024 PAYE 9-month cumulative tax deduction table with 3% AIDS levy.',
}

INPUTS = {
    'Taxable Income (ZiG)': 'wages',
}

# 9-month statutory table brackets: (upper_limit, rate, deduction)
BRACKETS = [
    (12204.0, 0.0, 0.0),
    (36612.0, 0.20, 2441.0),
    (122040.0, 0.25, 4271.0),
    (244080.0, 0.30, 10373.0),
    (366120.0, 0.35, 22577.0),
    (float('inf'), 0.40, 40883.0),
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
    5000, 10000, 12204,
    15000, 25000, 36612,
    50000, 80000, 122040,
    150000, 200000, 244080,
    300000, 350000, 366120,
    400000, 600000, 1000000,
]

def points():
    pts = []
    for w in SAMPLE_WAGES:
        pts.append({
            'family': 'single',
            'case': {'wages': w, 'age': 35},
            'amount': w,
            'edges': [12204, 36612, 122040, 244080, 366120],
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
