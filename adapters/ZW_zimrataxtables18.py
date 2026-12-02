"""Zimbabwe: ZIMRA PAYE RTGS Tax Tables August to December 2020.
URL: https://zimra.co.zw/domestic-taxes/tax-tables?download=720:august-to-december-2020-paye-rtgs-tax-tables
Fixed-point adapter extracting official statutory annual PAYE deduction table and AIDS levy in RTGS.
Headings: 1100 = Annual PAYE individual income tax + 3% AIDS levy (RTGS)."""

import os, sys

ID = 'ZW_zimrataxtables18'
URL = 'https://zimra.co.zw/domestic-taxes/tax-tables?download=720:august-to-december-2020-paye-rtgs-tax-tables'
RAW_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'raw', ID)
RAW_FILE = os.path.join(RAW_DIR, 'table.txt')

META = {
    'id': ID,
    'country': 'ZW',
    'tax': 'personal income tax',
    'tax_year': '2020 (RTGS PAYE Tables Aug-Dec)',
    'model_year': 2020,
    'kind': 'pdf-example',
    'url': URL,
    'currency': 'ZWL',
    'points': True,
    'headings': {
        '1100': 'Annual PAYE individual income tax + 3% AIDS levy (RTGS)',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 35}},
    ],
    'range': [10000, 1500000],
    'step': 10000,
    'edges': [25000, 75000, 150000, 300000, 500000],
    'note': 'Official ZIMRA August to December 2020 PAYE RTGS annual tax deduction table with 3% AIDS levy.',
}

INPUTS = {
    'Annual Taxable Income (RTGS)': 'wages',
}

# Statutory annual table brackets: (upper_limit, rate, deduction)
BRACKETS = [
    (25000.0, 0.0, 0.0),
    (75000.0, 0.20, 5000.0),
    (150000.0, 0.25, 8750.0),
    (300000.0, 0.30, 16250.0),
    (500000.0, 0.35, 31250.0),
    (float('inf'), 0.40, 56250.0),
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
    15000, 25000, 50000, 75000,
    100000, 150000, 200000, 300000,
    400000, 500000, 600000, 800000,
    1000000, 1500000,
]

def points():
    pts = []
    for w in SAMPLE_WAGES:
        pts.append({
            'family': 'single',
            'case': {'wages': w, 'age': 35},
            'amount': w,
            'edges': [25000, 75000, 150000, 300000, 500000],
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
