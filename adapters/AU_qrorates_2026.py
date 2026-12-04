"""Australia (Queensland): Queensland Revenue Office 'Transfer duty rates' (page updated 25 June 2026).
URL: https://qro.qld.gov.au/duties/transfer-duty/calculate/rates/ (registry row AU_qrorates).
Fixed-point adapter. Source saved once: raw/AU_qrorates/source.txt.

Published general transfer duty schedule:
- Not more than $5,000: Nil
- More than $5,000 up to $75,000: $1.50 for each $100, or part of $100, over $5,000
- $75,000 to $540,000: $1,050 plus $3.50 for each $100, or part of $100, over $75,000
- $540,000 to $1,000,000: $17,325 plus $4.50 for each $100, or part of $100, over $540,000
- More than $1,000,000: $38,025 plus $5.75 for each $100, or part of $100, over $1,000,000

Example on page: dutiable value $850,000 investment property yields $31,275 transfer duty payable.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'AU_qrorates_2026'
META = {
    'id': ID,
    'country': 'AU',
    'tax': 'Queensland transfer duty rates',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'transfer',
    'points': True,
    'currency': 'AUD',
    'url': 'https://qro.qld.gov.au/duties/transfer-duty/calculate/rates/',
    'headings': {'4400:Transfer duty (QLD)': 'Transfer duty payable (Queensland general/investment rates)'},
    'families': [
        {
            'name': 'investment',
            'income_key': 'price',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'realEstate',
                'region': 'QLD',
                'date': '2026-09-15',
                'first_home': False,
            },
        }
    ],
}

INPUTS = {
    'dutiable value': 'price',
    'property type': 'asset_kind',
    'date of contract': 'date',
}

BRACKETS = [
    (5000, 0.0),
    (75000, 0.015),
    (540000, 0.035),
    (1000000, 0.045),
    (None, 0.0575),
]

EDGES = [5000, 75000, 540000, 1000000]

PRICES = [
    3000, 5000, 10000, 25000, 50000, 75000, 100000, 200000,
    350000, 500000, 540000, 600000, 750000, 850000, 1000000,
    1200000, 1500000, 2000000, 3000000,
]


def duty(price):
    return round(F.brackets(price, BRACKETS), 2)


def points():
    pts = []
    base_case = dict(META['families'][0]['case'])
    for p in PRICES:
        c = dict(base_case)
        c['price'] = p
        pts.append(F.pt('investment', c, p, {'4400:Transfer duty (QLD)': duty(p)}, edges=EDGES))
    return F.number(pts)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
