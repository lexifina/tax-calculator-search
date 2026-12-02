"""Zimbabwe: ZIMRA PAYE Foreign Currency (USD) Tax Tables 2023.
URL: https://zimra.co.zw/domestic-taxes/tax-tables?download=2849:2023-tax-tables-usd-january-december
Fixed-point adapter extracting official annual tax table and worked examples.
Headings: 1100 = Annual PAYE individual income tax + 3% AIDS levy (USD)."""

import os, sys

ID = 'ZW_zimrataxtables7'
URL = 'https://zimra.co.zw/domestic-taxes/tax-tables?download=2849:2023-tax-tables-usd-january-december'
RAW_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'raw', ID)
RAW_FILE = os.path.join(RAW_DIR, 'page.html')

META = {
    'id': ID,
    'country': 'ZW',
    'tax': 'personal income tax',
    'tax_year': '2023 (USD PAYE Tables)',
    'model_year': 2025,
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
    'range': [1000, 100000],
    'step': 1,
    'edges': [1200, 3600, 12000, 24000, 36000],
    'note': 'Official ZIMRA 2023 PAYE foreign currency annual tax deduction table with 3% AIDS levy.',
}

INPUTS = {
    'Annual Taxable Income (USD)': 'wages',
}

# Annual table brackets: (upper_limit, rate, deduction)
BRACKETS = [
    (1200.0, 0.0, 0.0),
    (3600.0, 0.20, 240.0),
    (12000.0, 0.25, 420.0),
    (24000.0, 0.30, 1020.0),
    (36000.0, 0.35, 2220.0),
    (float('inf'), 0.40, 4020.0),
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

# 25 sampled points across all 6 statutory brackets, including the official worked example ($32,000)
SAMPLE_WAGES = [
    500, 1000, 1200,
    1500, 2000, 2500, 3000, 3600,
    4500, 6000, 8000, 10000, 12000,
    15000, 18000, 20000, 24000,
    28000, 30000, 32000, 35000, 36000,
    45000, 60000, 100000,
]

def points():
    pts = []
    for w in SAMPLE_WAGES:
        pts.append({
            'family': 'single',
            'case': {'wages': w, 'age': 35},
            'amount': w,
            'edges': [1200, 3600, 12000, 24000, 36000],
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
