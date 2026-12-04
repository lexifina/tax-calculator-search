"""City of Los Angeles (CA): Real Property Transfer Tax (Base 0.45% + Measure ULA) 2026.
Fixed-point adapter from official client-side JS calculator ulatax() on finance.lacity.gov/faq/measure-ula.
Effective for transactions closing after June 30, 2026 (date 2026-07-01).
Rates implemented by ulatax():
  price <= $100: $0
  $100 < price <= $5,400,000: 0.45% (base city transfer tax)
  $5,400,000 < price < $10,900,000: 4.45% (base 0.45% + ULA 4.0%)
  price >= $10,900,000: 5.95% (base 0.45% + ULA 5.5%)
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'US_dd2ae'
URL = 'https://finance.lacity.gov/faq/measure-ula'

META = {
    'id': ID,
    'country': 'US',
    'tax': 'City of Los Angeles (CA) Real Property Transfer Tax (Base + Measure ULA)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'js-app',
    'case_kind': 'transfer',
    'currency': 'USD',
    'points': True,
    'headings': {'4400': 'City of Los Angeles Real Property Transfer Tax (Base + Measure ULA), USD'},
    'families': [
        {
            'name': 'residential',
            'income_key': 'price',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'home',
                'region': 'CA',
                'date': '2026-07-01',
            },
        },
    ],
    'range': [100, 20000000],
    'step': 500000,
    'edges': [100, 101, 5400000, 5400001, 10899999, 10900000],
    'law_urls': [URL],
    'law_keywords': ['Measure ULA', 'Real Property Transfer Tax', 'Los Angeles Municipal Code', '5,400,000', '10,900,000'],
}

INPUTS = {
    'price_id': 'price (purchases[].price, USD)',
}


def _ulatax(price):
    if price >= 10900000:
        taxes = price * 0.0595
    elif price > 5400000 and price < 10900000:
        taxes = price * 0.0445
    elif price > 100 and price <= 5400000:
        taxes = price * 0.0045
    else:
        taxes = 0.0
    # Match JavaScript Math.round(taxes) for non-negative taxes
    return int(math.floor(taxes + 0.5))


def points():
    base = {
        'kind': 'transfer',
        'transfer': 'property',
        'asset_kind': 'home',
        'region': 'CA',
        'date': '2026-07-01',
    }
    amts = [100, 101, 500000, 1000000, 2500000, 5000000, 5400000, 5400001,
            6000000, 8000000, 10899999, 10900000, 10900001, 15000000, 20000000]
    edges = [100, 101, 5400000, 5400001, 10899999, 10900000]
    pts = []
    for p in amts:
        c = dict(base, price=p)
        pts.append(F.pt('residential', c, p, {'4400': float(_ulatax(p))}, edges=edges))
    return F.number(pts)


run = F.runner(ID, points, 'source.txt')
