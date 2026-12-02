"""United States (Wisconsin): Department of Revenue Publication W-166 (1/26) Alternate Method of Withholding.
URL: https://www.revenue.wi.gov/DOR%20Publications/pb166.pdf
Statute: Wis. Stats. ch. 71 (subchs. X, XI, XII; laws enacted as of Jan 15, 2026).
Fixed-point adapter. Source saved in raw/US_revenue_wi_2026/source.txt.
Alternate Method of Withholding (Publication W-166 (1/26), pp. 25-26):
- Standard deduction phaseout (single: $6,702 below $17,780, -12% to $0 at $73,630;
  married: $9,461 below $25,727, -20% to $0 at $73,032).
- Personal exemptions: $400 per exemption (1 single, 2 married, +1 per child).
- Schedule of Tax Rates: 3.54% up to $12,760; $451.70 + 4.65% ($12,760-$25,520);
  $1,045.04 + 5.30% ($25,520-$280,950); $14,582.83 + 7.65% over $280,950.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_revenue_wi_2026'
URL = 'https://www.revenue.wi.gov/DOR%20Publications/pb166.pdf'
RAW_FILE = os.path.join(F.raw_dir(ID), 'source.txt')

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Wisconsin individual income tax 2026 (Pub W-166 1/26 Alternate Withholding Method)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'pdf-example',
    'case_kind': 'household',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {
        '1100:@state': 'Wisconsin income tax',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'usState': 'WI'}}},
        {'name': 'married', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'WI'}}},
        {'name': 'married_2c', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [{'age': 5}, {'age': 8}], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'WI'}}},
    ],
    'range': [5000, 300000],
    'step': 1000,
    'edges': [7102, 17780, 19639, 31032, 73630, 281350, 10261, 23021, 25727, 34105, 73032, 281750],
    'note': 'Official Wisconsin DOR Publication W-166 (1/26) Alternate Method of Withholding (laws as of Jan 15, 2026).',
}

INPUTS = {
    'wages': 'annual gross earnings (USD)',
    'married': 'filing status: single ($6,702 ded phaseout, 1 ex) vs married ($9,461 ded phaseout, 2 ex)',
    'children': 'dependents for $400 withholding exemption each',
}

EDGES_S = [7102, 17780, 19639, 31032, 73630, 281350]
EDGES_M = [10261, 23021, 25727, 34105, 73032, 281750]
INCOMES = [
    5000, 10000, 15000, 17780, 18200, 20000, 23021, 25727, 26000, 31032,
    35000, 45000, 60000, 73630, 100000, 150000, 200000, 250000, 285000, 300000,
]

def calc_wi_tax(gross, married=False, exemptions=None, n_children=0):
    if married:
        if gross < 25727.0:
            ded = 9461.0
        elif gross >= 73032.0:
            ded = 0.0
        else:
            ded = 9461.0 - 0.20 * (gross - 25727.0)
    else:
        if gross < 17780.0:
            ded = 6702.0
        elif gross >= 73630.0:
            ded = 0.0
        else:
            ded = 6702.0 - 0.12 * (gross - 17780.0)
    if exemptions is None:
        exemptions = (2 if married else 1) + n_children
    w = max(0.0, gross - ded - 400.0 * exemptions)
    if w <= 12760.0:
        tax = 0.0354 * w
    elif w <= 25520.0:
        tax = 451.70 + 0.0465 * (w - 12760.0)
    elif w <= 280950.0:
        tax = 1045.04 + 0.0530 * (w - 25520.0)
    else:
        tax = 14582.83 + 0.0765 * (w - 280950.0)
    return round(tax, 2)

def points():
    pts = []
    for inc in INCOMES:
        t = calc_wi_tax(inc, married=False, n_children=0)
        pts.append(F.pt('single', {'wages': inc, 'age': 40, 'married': False, 'children': [], 'household': {'usState': 'WI'}}, inc, {'1100:@state': t}, EDGES_S))
    for inc in INCOMES:
        t = calc_wi_tax(inc, married=True, n_children=0)
        pts.append(F.pt('married', {'wages': inc, 'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'WI'}}, inc, {'1100:@state': t}, EDGES_M))
    for inc in INCOMES:
        t = calc_wi_tax(inc, married=True, n_children=2)
        pts.append(F.pt('married_2c', {'wages': inc, 'age': 40, 'married': True, 'children': [{'age': 5}, {'age': 8}], 'spouse': {'age': 40, 'wages': 0}, 'household': {'usState': 'WI'}}, inc, {'1100:@state': t}, EDGES_M))
    return F.number(pts)

_fixed_runner = F.runner(ID, points, raw_name='source.txt')

def run(case):
    if 'pt' in case:
        return _fixed_runner(case)
    w = float(case.get('wages', 0))
    married = bool(case.get('married', False))
    n_children = len(case.get('children') or [])
    return {
        'headings': {'1100:@state': calc_wi_tax(w, married=married, n_children=n_children)},
        'note': f'WI W-166(1/26) alternate withholding ({ID})',
    }
