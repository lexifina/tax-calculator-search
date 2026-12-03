"""Jersey: Land Transaction Tax Calculator (Rates correct as at 1st January 2026).

Official source: Government of Jersey (gov.je)
URL: https://www.gov.je/SiteCollectionDocuments/Tax%20and%20your%20money/higher%20rate%20calculator.xlsx
Fixed-point adapter transcribed directly from xl/worksheets/sheet2.xml of raw/JE_xhigher20r/higher_rate_calculator.xlsx.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'JE_xhigher20r'
URL = 'https://www.gov.je/SiteCollectionDocuments/Tax%20and%20your%20money/higher%20rate%20calculator.xlsx'
RAW_NAME = 'higher_rate_calculator.xlsx'
HEAD = '4400:Land Transaction Tax (Jersey)'

BASIC_CHARGE = 90.0

# (upper, base_D, thresh_E, rate_per_100_F, min_G) from sheet2.xml lookup tables
SR_TABLE = [
    (50000, 0, 0, 0.5, 10),
    (300000, 250, 50000, 1.5, 0),
    (500000, 4000, 300000, 2.0, 0),
    (700000, 8000, 500000, 3.0, 0),
    (1000000, 14000, 700000, 3.5, 0),
    (1500000, 24500, 1000000, 4.5, 0),
    (2000000, 47000, 1500000, 5.5, 0),
    (3000000, 74500, 2000000, 7.5, 0),
    (6000000, 149500, 3000000, 10.0, 0),
    (90000000, 449500, 6000000, 11.0, 0),
]

HR_TABLE = [
    (50000, 0, 0, 2.5, 10),
    (300000, 1250, 50000, 3.5, 0),
    (500000, 10000, 300000, 4.0, 0),
    (700000, 18000, 500000, 5.0, 0),
    (1000000, 28000, 700000, 5.5, 0),
    (1500000, 44500, 1000000, 6.5, 0),
    (2000000, 77000, 1500000, 7.5, 0),
    (3000000, 114500, 2000000, 9.5, 0),
    (6000000, 209500, 3000000, 12.0, 0),
    (90000000, 569500, 6000000, 13.0, 0),
]

CR_TABLE = [
    (50000, 0, 0, 0.5, 10),
    (300000, 250, 50000, 1.5, 0),
    (500000, 4000, 300000, 2.0, 0),
    (700000, 8000, 500000, 2.5, 0),
    (1000000, 13000, 700000, 3.0, 0),
    (1500000, 22000, 1000000, 3.5, 0),
    (2000000, 39500, 1500000, 4.0, 0),
    (120000000, 59500, 2000000, 5.0, 0),
]

EDGES = [50000, 300000, 350000, 500000, 600000, 700000, 1000000, 1500000, 2000000, 3000000, 6000000]
PRICES = [25000, 50000, 100000, 300000, 350000, 500000, 600000, 650000, 700000, 1000000, 1500000, 2000000, 3000000, 6000000]

META = {
    'id': ID,
    'country': 'JE',
    'tax': 'Land Transaction Tax (Government of Jersey, 2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'workbook',
    'case_kind': 'transfer',
    'points': True,
    'currency': 'GBP',
    'url': URL,
    'headings': {
        HEAD: 'Jersey Land Transaction Tax payable (incl. GBP 90 basic charge), GBP',
    },
    'families': [
        {'name': 'standard_residential', 'income_key': 'price',
         'case': {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home', 'first_home': False}},
        {'name': 'first_time_buyer', 'income_key': 'price',
         'case': {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home', 'first_home': True}},
        {'name': 'higher_rate', 'income_key': 'price',
         'case': {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home', 'second_home': True}},
        {'name': 'commercial', 'income_key': 'price',
         'case': {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'commercial'}},
    ],
    'edges': EDGES,
    'law_urls': [URL],
    'law_keywords': ['Taxation (Land Transactions) (Jersey) Law 2009', 'Land Transaction Tax', 'Higher Rate'],
}


def _band_charge(v, table):
    if v <= 0:
        return BASIC_CHARGE
    for up, d, e, f, g in table:
        if v <= up:
            duty = max(d + math.ceil((v - e) / 100.0) * f, g)
            return BASIC_CHARGE + duty
    up, d, e, f, g = table[-1]
    return BASIC_CHARGE + max(d + math.ceil((v - e) / 100.0) * f, g)


def _ftb_charge(v):
    if v <= 350000:
        return BASIC_CHARGE
    if v <= 600000:
        return BASIC_CHARGE + math.ceil((v - 350000) / 100.0) * 1.0
    if v <= 700000:
        sr = _band_charge(v, SR_TABLE)
        return sr - (8500.0 - (v - 600000) * 0.085)
    return _band_charge(v, SR_TABLE)


def points():
    pts = []
    specs = [
        ('standard_residential', {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home', 'first_home': False}, lambda v: _band_charge(v, SR_TABLE)),
        ('first_time_buyer', {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home', 'first_home': True}, _ftb_charge),
        ('higher_rate', {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home', 'second_home': True}, lambda v: _band_charge(v, HR_TABLE)),
        ('commercial', {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'commercial'}, lambda v: _band_charge(v, CR_TABLE)),
    ]
    for fam, base, fn in specs:
        for p in PRICES:
            c = dict(base)
            c['price'] = p
            pts.append(F.pt(fam, c, p, {HEAD: fn(p)}, EDGES))
    return F.number(pts)


run = F.runner(ID, points, RAW_NAME)
