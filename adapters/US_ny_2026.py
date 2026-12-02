"""United States (New York): NYS-50-T-NYS Individual Income Tax Withholding Tables (Effective Jan 1, 2026).
URL: https://www.tax.ny.gov/pdf/publications/withholding/nys50_t_nys.pdf
Fixed-point adapter. Source saved in raw/US_ny_2026/source.txt.
Table A (Annual, p. 14): Combined deduction and exemption allowance:
  Single: 7,400 + 1,000 * exemptions
  Married: 7,950 + 1,000 * exemptions
Method II Exact Calculation Method (Annual, pp. 17, 19) & Method III Top Income Tax Rates Method (p. 22).
Note: For NYS IT-2104, employee claims 0 exemptions for Single (no dependents) and 1 per dependent (e.g. 2 for 2 children).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_ny_2026'
URL = 'https://www.tax.ny.gov/pdf/publications/withholding/nys50_t_nys.pdf'
RAW_FILE = os.path.join(F.raw_dir(ID), 'source.txt')

META = {
    'id': ID,
    'country': 'US',
    'tax': 'New York State personal income tax withholding tables (NYS-50-T-NYS, Effective Jan 1, 2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'pdf-example',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {
        '1100:@state': 'New York State personal income tax withholding (annual)',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'usState': 'NY'}}},
        {'name': 'married_no_earner_2c', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [8, 12], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'NY'}}},
    ],
    'range': [5000, 300000],
    'step': 1000,
    'edges': [7400, 9950, 15900, 19100, 21300, 88050, 104200, 115050, 165050, 222800, 272800],
    'note': 'NYS-50-T-NYS (1/26), Table A (p. 14), Method II Annual (pp. 17, 19), Method III Annual (p. 22).',
}

INPUTS = {
    'wages': 'annual gross wages',
    'married': 'Single ($7,400 base ded+ex) vs Married ($7,950 base ded+ex + $1,000 per dependent)',
    'children': '$1,000 NY withholding exemption per dependent',
}

# Method II Annual brackets on net wages (gross - allowance): (lower, upper, base_tax, rate)
SINGLE_BRACKETS = [
    (0, 8500, 0.0, 0.0390),
    (8500, 11700, 332.00, 0.0440),
    (11700, 13900, 472.00, 0.0515),
    (13900, 80650, 586.00, 0.0540),
    (80650, 96800, 4190.00, 0.0590),
    (96800, 107650, 5143.00, 0.0703),
    (107650, 157650, 5906.00, 0.0753),
    (157650, 215400, 9673.00, 0.0640),
    (215400, 265400, 13369.00, 0.1144),
    (265400, 1077550, 19091.00, 0.0735),
]

MARRIED_BRACKETS = [
    (0, 8500, 0.0, 0.0390),
    (8500, 11700, 332.00, 0.0440),
    (11700, 13900, 472.00, 0.0515),
    (13900, 80650, 586.00, 0.0540),
    (80650, 96800, 4190.00, 0.0590),
    (96800, 107650, 5143.00, 0.0657),
    (107650, 157650, 5855.00, 0.0707),
    (157650, 211550, 9388.00, 0.0801),
    (211550, 323200, 13708.00, 0.0640),
    (323200, 373200, 20854.00, 0.1349),
    (373200, 1077550, 27600.00, 0.0735),
    (1077550, 2155350, 79369.00, 0.0765),
]

EDGES_SINGLE = [7400, 15900, 19100, 21300, 88050, 104200, 115050, 165050, 222800, 272800]
EDGES_MARRIED = [9950, 18450, 21650, 23850, 90600, 106750, 117600, 167600, 221500]

INCOMES = [
    5000, 10000, 15900, 20000, 30000, 50000, 75000, 90000, 105000,
    120000, 165000, 220000, 275000, 350000, 500000, 1200000, 2500000,
]

def calc_ny_withholding(gross, married=False, children=0):
    ex = children
    allow = (7950.0 if married else 7400.0) + 1000.0 * ex
    net = max(0.0, gross - allow)
    if net <= 0:
        return 0
    if married and net >= 2155350:
        if net < 5000000:
            return round(net * 0.1045)
        if net < 25000000:
            return round(net * 0.1110)
        return round(net * 0.1170)
    if (not married) and net >= 1077550:
        if net < 5000000:
            return round(net * 0.1045)
        if net < 25000000:
            return round(net * 0.1110)
        return round(net * 0.1170)
    brackets = MARRIED_BRACKETS if married else SINGLE_BRACKETS
    for lo, hi, base, rate in brackets:
        if lo <= net < hi:
            return round(base + rate * (net - lo))
    return 0

def points():
    pts = []
    for inc in INCOMES:
        t = calc_ny_withholding(inc, married=False, children=0)
        pts.append(F.pt('single', {'wages': inc, 'age': 40, 'married': False, 'children': [], 'household': {'usState': 'NY'}}, inc, {'1100:@state': float(t)}, EDGES_SINGLE))
    for inc in INCOMES:
        t = calc_ny_withholding(inc, married=True, children=2)
        pts.append(F.pt('married_no_earner_2c', {'wages': inc, 'age': 40, 'married': True, 'children': [8, 12], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'NY'}}, inc, {'1100:@state': float(t)}, EDGES_MARRIED))
    return F.number(pts)

_fixed_runner = F.runner(ID, points, raw_name='source.txt')

def run(case):
    if 'pt' in case:
        return _fixed_runner(case)
    w = float(case.get('wages', 0))
    married = bool(case.get('married', False))
    children = len(case.get('children') or [])
    t = calc_ny_withholding(w, married=married, children=children)
    return {'outputs': {'1100:@state': float(t)}, 'raw_file': RAW_FILE}

def snap(x):
    return int(round(x))
