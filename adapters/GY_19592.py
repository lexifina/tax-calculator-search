"""Guyana Revenue Authority (GRA): Value Added Tax (VAT) — Rates & Calculations (14%).

Official source: https://gra.gov.gy/tax-services/vat-services/how-to-calculate-vat/
Fixed-point adapter. Source saved once: raw/GY_19592/source.txt (Copyright 2026 GRA).
Rules published on the page:
  - Standard VAT rate: 14% on all local or imported goods and services, except exempt supplies.
  - VAT fraction for VAT-inclusive prices: 14% / (1 + 14%) = 7/57.
  - Published worked example: GYD 1,000 VAT-inclusive sale -> VAT = 1,000 * 7 / 57 = GYD 123
    (equivalent net price 1,000 * 50 / 57 = GYD 877.19; VAT = 14% of net).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'GY_19592'
URL = 'https://gra.gov.gy/tax-services/vat-services/how-to-calculate-vat/'

META = {
    'id': ID,
    'country': 'GY',
    'tax': 'Value-Added Tax (VAT) — 14% standard rate (GRA Rates & Calculations)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'supply',
    'points': True,
    'currency': 'GYD',
    'url': URL,
    'headings': {
        '5111': 'Value-Added Tax (14% of net supply, or 7/57 of VAT-inclusive price), GYD',
    },
    'families': [
        {
            'name': 'standard_supply',
            'income_key': 'net',
            'case': {'kind': 'supply', 'good': 'other', 'export': False, 'flags': {'consumptionTaxRegistered': True}},
        },
    ],
    'edges': [],
    'note': '14% standard VAT rate on taxable local/imported goods and services (VAT fraction 7/57; worked example GYD 1,000 inclusive -> GYD 123 VAT).',
}

INPUTS = {
    'net': 'Taxable supply value excluding VAT (GYD)',
    'good': 'other (standard-rated taxable supply)',
    'export': 'False (domestic taxable supply)',
}

NET_AMOUNTS = [
    100,
    500,
    877.19,   # GYD 1,000 VAT-inclusive worked example (1000 * 50 / 57) -> VAT GYD 122.81 (rounded 123 on page)
    1000,
    2500,
    5000,
    10000,
    25000,
    50000,
    100000,
    250000,
    500000,
    1000000,
    5000000,
    10000000,
]


def snap(x):
    return round(x, 2)


def points():
    pts = []
    for net in NET_AMOUNTS:
        vat = round(net * 0.14, 2)
        case = {'kind': 'supply', 'net': net, 'good': 'other', 'export': False, 'flags': {'consumptionTaxRegistered': True}}
        note = 'GRA worked example: GYD 1,000 VAT-inclusive -> 1000*7/57 = GYD 122.81 (rounded 123)' if net == 877.19 else ''
        pts.append(F.pt('standard_supply', case, net, {'5111': vat}, note=note))
    return F.number(pts)


run = F.runner(ID, points)
