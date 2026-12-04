"""Australia (Queensland): Queensland Revenue Office 'Transfer duty home concession rates' (updated 31 July 2026).
URL: https://qro.qld.gov.au/duties/transfer-duty/calculate/concession-rates/ (registry row AU_qroconcession).
Fixed-point adapter. Source saved once: raw/AU_qroconcession/source.txt.

Home concession rates (applicable for residential home transfer duty):
- Not more than $350,000: $1.00 for each $100 or part of $100 (1%)
- More than $350,000 to $540,000: $3,500 + $3.50 for every $100, or part of $100, over $350,000
- $540,000 to $1,000,000: $10,150 + $4.50 for every $100, or part of $100, over $540,000
- More than $1,000,000: $30,850 + $5.75 for every $100, or part of $100, over $1,000,000

First home concession (contracts signed on or after 9 June 2024):
Deduct concession amount from the duty calculated using home concession rate:
- Up to $709,999.99: deduct $17,350 (full nil duty up to $700,000)
- $710,000 to $719,999.99: deduct $15,615
- $720,000 to $729,999.99: deduct $13,880
- $730,000 to $739,999.99: deduct $12,145
- $740,000 to $749,999.99: deduct $10,410
- $750,000 to $759,999.99: deduct $8,675
- $760,000 to $769,999.99: deduct $6,940
- $770,000 to $779,999.99: deduct $5,205
- $780,000 to $789,999.99: deduct $3,470
- $790,000 to $799,999.99: deduct $1,735
- $800,000 or more: Nil deduction
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'AU_qroconcession_2026'
META = {
    'id': ID,
    'country': 'AU',
    'tax': 'Queensland transfer duty home concession rates',
    'tax_year': '2026-2027',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'transfer',
    'points': True,
    'currency': 'AUD',
    'url': 'https://qro.qld.gov.au/duties/transfer-duty/calculate/concession-rates/',
    'headings': {'4400': 'Transfer duty payable (Queensland home concession)'},
    'families': [
        {
            'name': 'home_concession',
            'income_key': 'price',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'home',
                'region': 'QLD',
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
                'date': '2026-09-15',
                'first_home': True,
            },
        },
    ],
}

INPUTS = {
    'dutiable value': 'price',
    'property type': 'asset_kind',
    'date of contract': 'date',
    'first home buyer': 'first_home',
}

HOME_BRACKETS = [
    (350000, 0.01),
    (540000, 0.035),
    (1000000, 0.045),
    (None, 0.0575),
]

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
    250000, 500000, 700000, 715000, 725000, 735000, 745000,
    755000, 765000, 775000, 785000, 795000, 800000, 950000, 1200000,
]


def duty_home(price):
    return round(F.brackets(price, HOME_BRACKETS), 2)


def first_home_deduction(price):
    if price < 710000:
        return 17350
    elif price < 720000:
        return 15615
    elif price < 730000:
        return 13880
    elif price < 740000:
        return 12145
    elif price < 750000:
        return 10410
    elif price < 760000:
        return 8675
    elif price < 770000:
        return 6940
    elif price < 780000:
        return 5205
    elif price < 790000:
        return 3470
    elif price < 800000:
        return 1735
    else:
        return 0


def duty_first_home(price):
    d = duty_home(price) - first_home_deduction(price)
    return round(max(0.0, d), 2)


def points():
    pts = []
    # Family 1: Home concession
    case_hc = dict(META['families'][0]['case'])
    for p in HOME_PRICES:
        c = dict(case_hc)
        c['price'] = p
        pts.append(F.pt('home_concession', c, p, {'4400': duty_home(p)}, edges=HOME_EDGES))

    # Family 2: First home concession
    case_fhc = dict(META['families'][1]['case'])
    for p in FIRST_HOME_PRICES:
        c = dict(case_fhc)
        c['price'] = p
        pts.append(F.pt('first_home_concession', c, p, {'4400': duty_first_home(p)}, edges=FIRST_HOME_EDGES))

    return F.number(pts)


run = F.runner('AU_qroconcession', points)


def snap(x):
    return int(round(x))
