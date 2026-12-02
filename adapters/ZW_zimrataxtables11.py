"""Zimbabwe: ZIMRA PAYE Tax Tables 2024 (ZWL).
URL: https://zimra.co.zw/domestic-taxes/tax-tables?download=3635:zwl-jan-dec-2024-tax-tables
Fixed-point adapter extracting official annual tax table and worked examples.
Headings: 1100 = Annual PAYE individual income tax + 3% AIDS levy (ZWL)."""

import os, sys

ID = 'ZW_zimrataxtables11'
URL = 'https://zimra.co.zw/domestic-taxes/tax-tables?download=3635:zwl-jan-dec-2024-tax-tables'
RAW_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'raw', ID)
RAW_FILE = os.path.join(RAW_DIR, 'page.html')

META = {
    'id': ID,
    'country': 'ZW',
    'tax': 'personal income tax',
    'tax_year': '2024 (ZWL PAYE Tables)',
    'model_year': 2025,
    'kind': 'pdf-example',
    'url': URL,
    'currency': 'ZWL',
    'points': True,
    'headings': {
        '1100': 'Annual PAYE individual income tax + 3% AIDS levy (ZWL)',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 35}},
    ],
    'range': [1000000, 500000000],
    'step': 100000,
    'edges': [9000000, 27000000, 90000000, 180000000, 270000000],
    'note': 'Official ZIMRA 2024 PAYE annual tax deduction table with 3% AIDS levy.',
}

INPUTS = {
    'Annual Taxable Income (ZWL)': 'wages',
}

# Annual table brackets: (upper_limit, rate, deduction)
BRACKETS = [
    (9000000.0, 0.0, 0.0),
    (27000000.0, 0.20, 1800000.0),
    (90000000.0, 0.25, 3150000.0),
    (180000000.0, 0.30, 7650000.0),
    (270000000.0, 0.35, 16650000.0),
    (float('inf'), 0.40, 30150000.0),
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
    1000000, 5000000, 9000000,
    12000000, 18000000, 27000000,
    36000000, 50000000, 90000000,
    100000000, 140000000, 180000000,
    200000000, 240000000, 270000000,
    300000000, 400000000, 500000000,
]

def points():
    pts = []
    for w in SAMPLE_WAGES:
        pts.append({
            'family': 'single',
            'case': {'wages': w, 'age': 35},
            'amount': w,
            'edges': [9000000, 27000000, 90000000, 180000000, 270000000],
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
