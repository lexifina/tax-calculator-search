"""Zimbabwe: ZIMRA PAYE Foreign Currency Tax Tables 2020 (USD).
URL: https://zimra.co.zw/domestic-taxes/tax-tables?download=538:tax-tables-usd-2020
Fixed-point adapter extracting official statutory annual PAYE deduction table and AIDS levy in USD.
Headings: 1100 = Annual PAYE individual income tax + 3% AIDS levy (USD)."""

import os, sys

ID = 'ZW_zimrataxtables17'
URL = 'https://zimra.co.zw/domestic-taxes/tax-tables?download=538:tax-tables-usd-2020'
RAW_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'raw', ID)
RAW_FILE = os.path.join(RAW_DIR, 'table.txt')

META = {
    'id': ID,
    'country': 'ZW',
    'tax': 'personal income tax',
    'tax_year': '2020 (USD PAYE Tables)',
    'model_year': 2020,
    'kind': 'pdf-example',
    'url': URL,
    'currency': 'USD',
    'points': True,
    'headings': {
        '1100': 'Annual PAYE individual income tax + 3% AIDS levy (USD)',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 35}},
    ],
    'range': [200, 100000],
    'step': 500,
    'edges': [490, 2100, 7000, 14000, 21000],
    'note': 'Official ZIMRA 2020 PAYE foreign currency (USD) annual tax deduction table with 3% AIDS levy.',
}

INPUTS = {
    'Annual Taxable Income (USD)': 'wages',
}

# Statutory annual table brackets: (upper_limit, rate, deduction)
BRACKETS = [
    (490.0, 0.0, 0.0),
    (2100.0, 0.20, 98.0),
    (7000.0, 0.25, 203.0),
    (14000.0, 0.30, 553.0),
    (21000.0, 0.35, 1253.0),
    (float('inf'), 0.40, 2303.0),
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
    300, 490, 1000, 2100,
    4000, 7000, 10000, 14000,
    18000, 21000, 30000, 50000,
    75000, 100000,
]

def points():
    pts = []
    for w in SAMPLE_WAGES:
        pts.append({
            'family': 'single',
            'case': {'wages': w, 'age': 35},
            'amount': w,
            'edges': [490, 2100, 7000, 14000, 21000],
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
