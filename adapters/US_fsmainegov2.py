"""US (Maine): Real Estate Transfer Tax (RETT) (fixed-point adapter).

Official source: https://www.maine.gov/revenue/taxes/property-tax/transfer-tax
Saved in raw/US_fsmainegov2/page1.html (36 M.R.S. §§ 4641-4641-N, eff. Nov. 1, 2025 and in force 2026).

Maine Real Estate Transfer Tax rate schedule:
  - Base tax: $2.20 per $500 or fractional part of $500 of property value (imposed 1/2 seller, 1/2 buyer)
  - Additional tax (transfers on or after Nov. 1, 2025 with value > $1,000,000):
    $3.80 per $500 or fractional part of $500 of value exceeding $1,000,000
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_fsmainegov2'
URL = 'https://www.maine.gov/revenue/taxes/property-tax/transfer-tax'

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Maine real estate transfer tax (RETT)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'transfer',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {
        '4400': 'Maine Real Estate Transfer Tax (total seller+buyer, USD)',
    },
    'families': [
        {'name': 'me_rett', 'income_key': 'price', 'case': {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home', 'region': 'ME', 'household': {'usState': 'ME', 'state': 'ME'}}},
    ],
    'note': 'Maine Revenue Services RETT (36 M.R.S. s. 4641-A, eff. Nov 1, 2025 / 2026): $2.20 per $500 (or fraction) + additional $3.80 per $500 (or fraction) on value > $1,000,000.',
}

EDGES = [1_000_000]
PRICES = [
    100_000, 250_000, 250_001, 500_000, 750_000,
    999_500, 1_000_000, 1_000_001, 1_000_500, 1_000_501,
    1_500_000, 2_000_000, 5_000_000,
]


def rett_total(price):
    base = math.ceil(price / 500) * 2.20
    addl = math.ceil((price - 1_000_000) / 500) * 3.80 if price > 1_000_000 else 0.0
    return round(base + addl, 2)


def points():
    pts = []
    for price in PRICES:
        tax = rett_total(price)
        case = {
            'kind': 'transfer',
            'transfer': 'property',
            'asset_kind': 'home',
            'first_home': False,
            'additional_home': False,
            'non_resident': False,
            'buyer': 'individual',
            'region': 'ME',
            'household': {'usState': 'ME', 'state': 'ME'},
            'used': True,
            'date': '2026-06-01',
            'price': price,
        }
        pts.append(F.pt('me_rett', case, price, {'4400': tax}, edges=EDGES, note=f'ME RETT on ${price:,}'))
    return F.number(pts)


run = F.runner(ID, points, raw_name='page1.html')
