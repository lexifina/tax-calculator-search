"""Zimbabwe: ZIMRA PAYE Foreign Currency Tax Tables January to December 2021 (USD).
URL: https://zimra.co.zw/domestic-taxes/tax-tables?download=847:tax-tables-usd-2021-jan-dec
Fixed-point adapter extracting official statutory annual PAYE deduction table and AIDS levy in USD.
Headings: 1100 = Annual PAYE individual income tax + 3% AIDS levy (USD)."""

import os, sys

ID = 'ZW_zimrataxtables21'
URL = 'https://zimra.co.zw/domestic-taxes/tax-tables?download=847:tax-tables-usd-2021-jan-dec'
RAW_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'raw', ID)
RAW_FILE = os.path.join(RAW_DIR, 'table.txt')

META = {
    'id': ID,
    'country': 'ZW',
    'tax': 'personal income tax',
    'tax_year': '2021 (USD PAYE Tables Jan-Dec)',
    'model_year': 2021,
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
    'range': [500, 120000],
    'step': 1000,
    'edges': [840, 3600, 12000, 24000, 36000],
    'note': 'Official ZIMRA January to December 2021 PAYE foreign currency (USD) annual tax deduction table with 3% AIDS levy.',
}

INPUTS = {
    'Annual Taxable Income (USD)': 'wages',
}

# Statutory annual table brackets: (upper_limit, rate, deduction)
BRACKETS = [
    (840.0, 0.0, 0.0),
    (3600.0, 0.20, 168.0),
    (12000.0, 0.25, 348.0),
    (24000.0, 0.30, 948.0),
    (36000.0, 0.35, 2148.0),
    (float('inf'), 0.40, 3948.0),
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
    500, 840, 2000, 3600,
    8000, 12000, 18000, 24000,
    30000, 36000, 40000, 60000,
    80000, 100000, 120000,
]

def points():
    pts = []
    for w in SAMPLE_WAGES:
        pts.append({
            'family': 'single',
            'case': {'wages': w, 'age': 35},
            'amount': w,
            'edges': [840, 3600, 12000, 24000, 36000],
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
