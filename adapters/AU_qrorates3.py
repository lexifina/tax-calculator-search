"""Australia (Queensland): Petroleum royalty rates (Petroleum and Gas (Royalty) Regulation 2021).
URL: https://qro.qld.gov.au/royalty/calculate-petroleum/rates/
Fixed-point adapter (b70, 1 Dec 2026). Source saved once: raw/AU_qrorates3/source.txt.

Statutory tiers (ss. 16, 20, 25, 30 of Petroleum and Gas (Royalty) Regulation 2021):
  - Domestic gas ($/GJ): <=$3: 0.02*P; >$3..$8: 0.06 + 0.08*(P-3); >$8: 0.46 + 0.10*(P-8)
  - Supply gas ($/GJ):   <=$3: 0.05*P; >$3..$8: 0.15 + 0.10*(P-3); >$8: 0.65 + 0.125*(P-8)
  - Project gas ($/GJ):  <=$9: 0.03*P; >$9..$14: 0.27 + 0.09*(P-9); >$14: 0.72 + 0.125*(P-14)
  - Liquid petroleum ($/bbl): <=$50: 0.03*P; >$50..$100: 1.50 + 0.115*(P-50); >$100: 7.25 + 0.125*(P-100)
Royalty rate ($/GJ or $/bbl) is rounded down to 4 decimal places.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'AU_qrorates3'
URL = 'https://qro.qld.gov.au/royalty/calculate-petroleum/rates/'

META = {
    'id': ID,
    'country': 'AU',
    'tax': 'Queensland petroleum royalty',
    'tax_year': '2026-27',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'company',
    'points': True,
    'currency': 'AUD',
    'url': URL,
    'headings': {'5120': 'Queensland petroleum royalty'},
    'families': [
        {'name': 'domestic_gas', 'income_key': 'company.profit', 'case': {'kind': 'company', 'company': {'region': 'QLD'}}},
        {'name': 'supply_gas', 'income_key': 'company.profit', 'case': {'kind': 'company', 'company': {'region': 'QLD'}}},
        {'name': 'project_gas', 'income_key': 'company.profit', 'case': {'kind': 'company', 'company': {'region': 'QLD'}}},
        {'name': 'liquid_petroleum', 'income_key': 'company.profit', 'case': {'kind': 'company', 'company': {'region': 'QLD'}}},
    ],
    'extra_inputs': {
        'petroleum_type': 'domestic_gas | supply_gas | project_gas | liquid_petroleum',
        'avg_sales_price': 'Average sales price in AUD/GJ (gas) or AUD/bbl (liquid petroleum)',
        'volume': 'Volume produced/sold in GJ (gas) or bbl (liquid petroleum)',
    },
    'note': 'Petroleum and Gas (Royalty) Regulation 2021 ss. 16, 20, 25, 30; rate rounded down to 4 decimal places.',
}

INPUTS = {'petroleum_type': 'petroleum_type', 'avg_sales_price': 'avg_sales_price', 'volume': 'volume'}


def _floor4(x):
    return math.floor(x * 10000.0 + 1e-12) / 10000.0


def royalty_rate(ptype, price):
    p = _floor4(price)
    if ptype == 'domestic_gas':
        if p <= 3:
            r = 0.02 * p
        elif p <= 8:
            r = 0.06 + 0.08 * (p - 3)
        else:
            r = 0.46 + 0.10 * (p - 8)
    elif ptype == 'supply_gas':
        if p <= 3:
            r = 0.05 * p
        elif p <= 8:
            r = 0.15 + 0.10 * (p - 3)
        else:
            r = 0.65 + 0.125 * (p - 8)
    elif ptype == 'project_gas':
        if p <= 9:
            r = 0.03 * p
        elif p <= 14:
            r = 0.27 + 0.09 * (p - 9)
        else:
            r = 0.72 + 0.125 * (p - 14)
    elif ptype == 'liquid_petroleum':
        if p <= 50:
            r = 0.03 * p
        elif p <= 100:
            r = 1.50 + 0.115 * (p - 50)
        else:
            r = 7.25 + 0.125 * (p - 100)
    else:
        raise ValueError(ptype)
    return _floor4(r)


CASES = [
    ('domestic_gas', 2.0, 100000),
    ('domestic_gas', 3.0, 100000),
    ('domestic_gas', 5.0, 100000),
    ('domestic_gas', 8.0, 100000),
    ('domestic_gas', 12.0, 100000),
    ('supply_gas', 2.5, 100000),
    ('supply_gas', 6.0, 100000),
    ('supply_gas', 12.0, 100000),
    ('project_gas', 7.0, 100000),
    ('project_gas', 11.0, 100000),
    ('project_gas', 16.0, 100000),
    ('liquid_petroleum', 40.0, 10000),
    ('liquid_petroleum', 75.0, 10000),
    ('liquid_petroleum', 120.0, 10000),
]


def points():
    pts = []
    for ptype, price, vol in CASES:
        rate = royalty_rate(ptype, price)
        royalty = round(rate * vol, 2)
        rev = round(price * vol, 2)
        case = {
            'kind': 'company',
            'company': {'region': 'QLD'},
            'extra': {'petroleum_type': ptype, 'avg_sales_price': price, 'volume': vol},
        }
        pts.append(F.pt(ptype, case, rev, {'5120': royalty}, [], note=f'P={price}, V={vol}, rate={rate:.4f}'))
    return F.number(pts)


run = F.runner(ID, points)


def snap(x):
    return round(x, 2)
