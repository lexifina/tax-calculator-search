"""US (Washington): State Real Estate Excise Tax (REET) graduated schedule (fixed-point adapter).

Official source: https://dor.wa.gov/taxes-rates/other-taxes/real-estate-excise-tax
Saved in raw/US_fsdorwagov2/page.html (RCW 82.45.060, effective Jan 1, 2023 through 2026).

Graduated state REET schedule (general real property, excl. timberland/agriculture):
  <= $525,000:               1.10%
  $525,000.01 - $1,525,000:  1.28%
  $1,525,000.01 - $3,025,000: 2.75%
  > $3,025,000:              3.00%
(Separate $5 state technology fee not included in percentage rate schedule.)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_fsdorwagov2'
URL = 'https://dor.wa.gov/taxes-rates/other-taxes/real-estate-excise-tax'

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Washington State real estate excise tax (REET)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'transfer',
    'points': True,
    'currency': 'USD',
    'url': URL,
    'headings': {'4400': 'Washington State real estate excise tax (USD)'},
    'families': [
        {'name': 'wa_reet_state', 'income_key': 'price', 'case': {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home', 'region': 'WA'}},
    ],
    'note': 'WA DOR graduated state REET (RCW 82.45.060, eff Jan 1, 2023-2026): 1.10%/1.28%/2.75%/3.00% at $525k/$1.525M/$3.025M thresholds.',
}

TABLE = [(525_000, 0.0110), (1_525_000, 0.0128), (3_025_000, 0.0275), (None, 0.0300)]
EDGES = [525_000, 1_525_000, 3_025_000]
PRICES = [
    100_000, 250_000, 400_000, 500_000, 525_000, 525_001,
    600_000, 750_000, 1_000_000, 1_250_000, 1_525_000, 1_525_001,
    1_750_000, 2_000_000, 2_500_000, 3_025_000, 3_025_001, 4_000_000, 5_000_000, 10_000_000,
]


def points():
    pts = []
    for price in PRICES:
        tax = round(F.brackets(price, TABLE), 2)
        case = {
            'kind': 'transfer',
            'transfer': 'property',
            'asset_kind': 'home',
            'first_home': False,
            'additional_home': False,
            'non_resident': False,
            'buyer': 'individual',
            'region': 'WA',
            'used': True,
            'date': '2026-06-01',
            'price': price,
        }
        pts.append(F.pt('wa_reet_state', case, price, {'4400': tax}, edges=EDGES, note=f'WA graduated state REET on ${price:,}'))
    return F.number(pts)


run = F.runner(ID, points, raw_name='page.html')
