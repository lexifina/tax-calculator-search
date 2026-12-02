"""United States (Delaware): Division of Revenue Employer Withholding Tables.
URL: https://revenue.delaware.gov/employers-guide-withholding-tables/
Statute: 30 Del. C. § 1151, § 1152; Monthly Withholding Bracket Table (month.pdf).
Fixed-point adapter. Source saved in raw/US_revenueemployers/source.txt.
Monthly bracket table with columns for 0 to 8 personal exemption credits ($110 credit/yr each).
Annual figures = monthly table figures * 12.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_revenueemployers'
URL = 'https://revenue.delaware.gov/employers-guide-withholding-tables/'
RAW_FILE = os.path.join(F.raw_dir(ID), 'source.txt')

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Delaware state wage withholding tax (monthly bracket table)',
    'tax_year': '2025',
    'model_year': 2025,
    'kind': 'table',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {
        '1100:@state': 'Delaware state wage withholding (annualized)',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'state': 'DE'}}},
        {'name': 'married', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'state': 'DE'}}},
    ],
    'range': [4000, 80000],
    'step': 1000,
    'edges': [9600, 12000, 14400, 24000, 60000],
    'note': 'Official Delaware Division of Revenue Monthly Withholding Table (month.pdf). Annualized = monthly * 12.',
}

INPUTS = {
    'wages': 'annual gross wages (monthly wages * 12)',
    'married': 'filing status: single (1 personal exemption credit) vs married (2 personal exemption credits)',
}

# Parse table from source.txt once
TABLE = []
if os.path.exists(RAW_FILE):
    with open(RAW_FILE) as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) == 11:
                try:
                    low = float(parts[0])
                    high = float(parts[1])
                    vals = [float(p) for p in parts[2:]]
                    TABLE.append((low, high, vals))
                except ValueError:
                    pass

def lookup_monthly_withholding(monthly_wage, exemptions):
    ex = max(0, min(8, int(exemptions)))
    for low, high, vals in TABLE:
        if low <= monthly_wage < high:
            return vals[ex]
    if TABLE and monthly_wage < TABLE[0][0]:
        return 0.0
    return None

WAGES = [
    4000, 6000, 8000, 10000, 12000, 14000, 16000, 18000, 20000, 24000,
    28000, 32000, 36000, 40000, 45000, 50000, 55000, 60000, 70000, 80000,
]

EDGES_SINGLE = [9600, 12000, 14400, 24000, 60000]
EDGES_MARRIED = [12000, 14400, 24000, 60000]

def points():
    pts = []
    # Single (1 exemption credit)
    for inc in WAGES:
        m = inc / 12.0
        val_m = lookup_monthly_withholding(m, 1) or 0.0
        tax = round(val_m * 12.0, 2)
        pts.append(F.pt('single', {'wages': inc, 'age': 40, 'married': False, 'children': [], 'household': {'state': 'DE'}}, inc, {'1100:@state': float(tax)}, EDGES_SINGLE))
    # Married (2 exemption credits)
    for inc in WAGES:
        m = inc / 12.0
        val_m = lookup_monthly_withholding(m, 2) or 0.0
        tax = round(val_m * 12.0, 2)
        pts.append(F.pt('married', {'wages': inc, 'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'state': 'DE'}}, inc, {'1100:@state': float(tax)}, EDGES_MARRIED))
    return F.number(pts)

_fixed_runner = F.runner(ID, points, raw_name='source.txt')

def run(case):
    if 'pt' in case:
        return _fixed_runner(case)
    w = float(case.get('wages', 0))
    married = bool(case.get('married', False))
    children = len(case.get('children', []))
    ex = (2 if married else 1) + children
    m = w / 12.0
    val_m = lookup_monthly_withholding(m, ex)
    if val_m is None and TABLE and m >= TABLE[-1][1]:
        # Over $7,000/mo - compute on annualized basis
        std_ded = 6500.0 if married else 3250.0
        t = max(0.0, w - std_ded)
        b = [(2000.0, 0.0), (5000.0, 0.022), (10000.0, 0.039), (20000.0, 0.048), (25000.0, 0.052), (60000.0, 0.0555), (None, 0.066)]
        tax_before = F.brackets(t, b)
        cred = ex * 110.0
        tax = max(0.0, tax_before - cred)
    else:
        tax = (val_m or 0.0) * 12.0
    return {
        'outputs': {'1100:@state': round(float(tax), 2)},
        'raw_file': RAW_FILE,
    }

def snap(x):
    return int(round(x))
