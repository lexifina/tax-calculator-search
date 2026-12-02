"""Australia (Queensland): Transfer duty calculator (Route 3 official QRO tables & concessions).
Original calculator: http://amun.osr.qld.gov.au/sap/osrqld/wd_tfr_calc_com?WDDISABLEUSERPERSONALIZATION=X
  (Queensland Office of State Revenue legacy SAP WebDynpro transfer duty calculator; returns empty 0-byte body).
Official Queensland Revenue Office (same authority, qro.qld.gov.au) sources saved in raw/AU_amunwdtfrcal/source.txt:
  - https://qro.qld.gov.au/duties/transfer-duty/calculate/rates/ (updated 25 June 2026)
  - https://qro.qld.gov.au/duties/transfer-duty/calculate/concession-rates/ (home & first home concession schedules)
  - https://qro.qld.gov.au/duties/transfer-duty/concessions/homes/home-concession/ (updated 31 July 2026)
  - https://qro.qld.gov.au/duties/transfer-duty/concessions/homes/first-home/ (updated 31 July 2026)

General (investment/commercial) transfer duty rates:
  - <= $5,000: Nil
  - > $5,000 to $75,000: $1.50 per $100 or part of $100 over $5,000
  - > $75,000 to $540,000: $1,050 + $3.50 per $100 or part of $100 over $75,000
  - > $540,000 to $1,000,000: $17,325 + $4.50 per $100 or part of $100 over $540,000
  - > $1,000,000: $38,025 + $5.75 per $100 or part of $100 over $1,000,000
  (Note: AU KEPT model does not model QLD general/investment transfers; only home and first_home are modelled.)

Home concession rates (used for residential home and as base for first home concession):
  - <= $350,000: $1.00 per $100 or part of $100
  - > $350,000 to $540,000: $3,500 + $3.50 per $100 or part of $100 over $350,000
  - > $540,000 to $1,000,000: $10,150 + $4.50 per $100 or part of $100 over $540,000
  - > $1,000,000: $30,850 + $5.75 per $100 or part of $100 over $1,000,000

First home concession (contracts signed on or after 9 June 2024; confirmed active in 2026-27):
  Subtract from home concession duty:
  - <= $709,999.99: $17,350; then steps down by $1,735 per $10,000 band until $800,000+ ($0).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'AU_amunwdtfrcal'
META = {
    'id': ID,
    'country': 'AU',
    'tax': 'Queensland transfer duty calculator',
    'tax_year': '2026-27',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'transfer',
    'points': True,
    'currency': 'AUD',
    'url': 'http://amun.osr.qld.gov.au/sap/osrqld/wd_tfr_calc_com?WDDISABLEUSERPERSONALIZATION=X',
    'headings': {'4400:Transfer duty (QLD)': 'Transfer duty payable (QLD, AUD)'},
    'families': [
        {
            'name': 'home_concession',
            'income_key': 'price',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'home',
                'region': 'QLD',
                'household': {'region': 'QLD'},
                'date': '2026-09-15',
                'first_home': False,
            },
        },
        {
            'name': 'first_home_concession',
            'income_key': 'price',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'home',
                'region': 'QLD',
                'household': {'region': 'QLD'},
                'date': '2026-09-15',
                'first_home': True,
                'used': True,
            },
        },
    ],
    'secondary_source': {
        'route': 3,
        'url': 'https://qro.qld.gov.au/duties/transfer-duty/calculate/concession-rates/',
        'snapshot': '2026-07-31',
        'note': 'Official Queensland Revenue Office (same authority as legacy amun.osr.qld.gov.au) transfer duty & home/first-home concession schedules for 2026-27.',
    },
}

INPUTS = {
    'Dutiable value (AUD)': 'price',
    'Property type': 'asset_kind',
    'Date of contract': 'date',
    'First home buyer': 'first_home',
}

HOME_EDGES = [350000, 540000, 1000000]
FIRST_HOME_EDGES = [
    350000, 540000, 700000, 710000, 720000, 730000, 740000,
    750000, 760000, 770000, 780000, 790000, 800000, 1000000,
]

HOME_PRICES = [
    50000, 150000, 250000, 350000, 400000, 500000, 540000,
    650000, 800000, 950000, 1000000, 1250000, 1500000,
]
FIRST_HOME_PRICES = [
    250000, 500000, 650000, 700000, 715000, 725000, 730000, 745000,
    755000, 765000, 775000, 785000, 795000, 800000, 850000, 950000, 1200000,
]


def _per_100(amount):
    return math.ceil(amount / 100.0) if amount > 0 else 0


def duty_home(price):
    if price <= 350000:
        return round(_per_100(price) * 1.0, 2)
    elif price <= 540000:
        return round(3500.0 + _per_100(price - 350000) * 3.5, 2)
    elif price <= 1000000:
        return round(10150.0 + _per_100(price - 540000) * 4.5, 2)
    else:
        return round(30850.0 + _per_100(price - 1000000) * 5.75, 2)


def first_home_deduction(price):
    if price < 710000:
        return 17350.0
    elif price < 720000:
        return 15615.0
    elif price < 730000:
        return 13880.0
    elif price < 740000:
        return 12145.0
    elif price < 750000:
        return 10410.0
    elif price < 760000:
        return 8675.0
    elif price < 770000:
        return 6940.0
    elif price < 780000:
        return 5205.0
    elif price < 790000:
        return 3470.0
    elif price < 800000:
        return 1735.0
    else:
        return 0.0


def duty_first_home(price):
    return round(max(0.0, duty_home(price) - first_home_deduction(price)), 2)


def points():
    pts = []
    case_hc = dict(META['families'][0]['case'])
    for p in HOME_PRICES:
        c = dict(case_hc)
        c['price'] = p
        pts.append(F.pt('home_concession', c, p, {'4400:Transfer duty (QLD)': duty_home(p)}, edges=HOME_EDGES))

    case_fhc = dict(META['families'][1]['case'])
    for p in FIRST_HOME_PRICES:
        c = dict(case_fhc)
        c['price'] = p
        pts.append(F.pt('first_home_concession', c, p, {'4400:Transfer duty (QLD)': duty_first_home(p)}, edges=FIRST_HOME_EDGES))

    return F.number(pts)


run = F.runner(ID, points)


def snap(x):
    return int(round(x))
