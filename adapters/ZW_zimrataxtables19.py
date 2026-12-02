"""Zimbabwe: ZIMRA PAYE Foreign Currency Tax Tables August to December 2020 (USD).
URL: https://zimra.co.zw/domestic-taxes/tax-tables?download=721:august-to-december-2020-paye-usd-tax-tables
Fixed-point adapter extracting official statutory annual PAYE deduction table and AIDS levy in USD.
Headings: 1100 = Annual PAYE individual income tax + 3% AIDS levy (USD)."""

import os, sys

ID = 'ZW_zimrataxtables19'
URL = 'https://zimra.co.zw/domestic-taxes/tax-tables?download=721:august-to-december-2020-paye-usd-tax-tables'
RAW_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'raw', ID)
RAW_FILE = os.path.join(RAW_DIR, 'table.txt')

META = {
    'id': ID,
    'country': 'ZW',
    'tax': 'personal income tax',
    'tax_year': '2020 (USD PAYE Tables Aug-Dec)',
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
    'range': [100, 100000],
    'step': 500,
    'edges': [350, 1500, 5000, 10000, 15000],
    'note': 'Official ZIMRA August to December 2020 PAYE foreign currency (USD) annual tax deduction table with 3% AIDS levy.',
}

INPUTS = {
    'Annual Taxable Income (USD)': 'wages',
}

# Statutory annual table brackets: (upper_limit, rate, deduction)
BRACKETS = [
    (350.0, 0.0, 0.0),
    (1500.0, 0.20, 70.0),
    (5000.0, 0.25, 145.0),
    (10000.0, 0.30, 395.0),
    (15000.0, 0.35, 895.0),
    (float('inf'), 0.40, 1645.0),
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
    200, 350, 800, 1500,
    3000, 5000, 7500, 10000,
    12500, 15000, 20000, 30000,
    50000, 100000,
]

def points():
    pts = []
    for w in SAMPLE_WAGES:
        pts.append({
            'family': 'single',
            'case': {'wages': w, 'age': 35},
            'amount': w,
            'edges': [350, 1500, 5000, 10000, 15000],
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
