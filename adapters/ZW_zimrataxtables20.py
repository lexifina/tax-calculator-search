"""Zimbabwe: ZIMRA PAYE RTGS Tax Tables January to December 2021.
URL: https://zimra.co.zw/domestic-taxes/tax-tables?download=846:tax-tables-rtgs-2021-jan-dec
Fixed-point adapter extracting official statutory annual PAYE deduction table and AIDS levy in RTGS.
Headings: 1100 = Annual PAYE individual income tax + 3% AIDS levy (RTGS)."""

import os, sys

ID = 'ZW_zimrataxtables20'
URL = 'https://zimra.co.zw/domestic-taxes/tax-tables?download=846:tax-tables-rtgs-2021-jan-dec'
RAW_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'raw', ID)
RAW_FILE = os.path.join(RAW_DIR, 'table.txt')

META = {
    'id': ID,
    'country': 'ZW',
    'tax': 'personal income tax',
    'tax_year': '2021 (RTGS PAYE Tables Jan-Dec)',
    'model_year': 2021,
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
    'range': [50000, 6000000],
    'step': 50000,
    'edges': [120000, 360000, 720000, 1440000, 3000000],
    'note': 'Official ZIMRA January to December 2021 PAYE RTGS annual tax deduction table with 3% AIDS levy.',
}

INPUTS = {
    'Annual Taxable Income (RTGS)': 'wages',
}

# Statutory annual table brackets: (upper_limit, rate, deduction)
BRACKETS = [
    (120000.0, 0.0, 0.0),
    (360000.0, 0.20, 24000.0),
    (720000.0, 0.25, 42000.0),
    (1440000.0, 0.30, 78000.0),
    (3000000.0, 0.35, 150000.0),
    (float('inf'), 0.40, 300000.0),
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
    80000, 120000, 240000, 360000,
    500000, 720000, 1000000, 1440000,
    2000000, 3000000, 4000000, 5000000,
]

def points():
    pts = []
    for w in SAMPLE_WAGES:
        pts.append({
            'family': 'single',
            'case': {'wages': w, 'age': 35},
            'amount': w,
            'edges': [120000, 360000, 720000, 1440000, 3000000],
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
