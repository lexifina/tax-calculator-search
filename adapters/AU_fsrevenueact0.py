"""Australia (ACT): Conveyance duty (non-commercial property), 2026-27 (fixed-point adapter from archived official copies).
Official calculator URL: https://www.revenue.act.gov.au/help-and-resources/calculators/calculate-your-conveyance-duty
Archived official ACT Revenue Office sources (copy):
  - copy of 2026-10-05:
    https://www.revenue.act.gov.au/site-configuration/calculators/apis/conveyance-duty-2026-27
  - copy of 2026-07-12:
    https://www.revenue.act.gov.au/rates-and-property-charges/conveyance-duty-stamp-duty/conveyance-duty-for-non-commercial-property

Taxation Administration (Amounts Payable—Duty) Determination 2026 DI2026-155
(Non-commercial property transactions on or after 1 July 2025, effective 01/07/2025 to 30/06/2027):

Table 1 — Eligible owner occupier transaction:
  - Up to $260,000: $0.28 per $100 or part thereof
  - $260,001 to $300,000: $728 + $2.20 per $100 or part thereof over $260,000
  - $300,001 to $500,000: $1,608 + $3.40 per $100 or part thereof over $300,000
  - $500,001 to $750,000: $8,408 + $4.32 per $100 or part thereof over $500,000
  - $750,001 to $1,000,000: $19,208 + $5.90 per $100 or part thereof over $750,000
  - $1,000,001 to $1,455,000: $33,958 + $6.40 per $100 or part thereof over $1,000,000
  - More than $1,455,000: flat rate of $4.54 per $100 applied to total transaction value

Table 2 — Transaction that is not an eligible owner occupier transaction (non-owner occupier):
  - Up to $200,000: $1.20 per $100 or part thereof
  - $200,001 to $300,000: $2,400 + $2.20 per $100 or part thereof over $200,000
  - $300,001 to $500,000: $4,600 + $3.40 per $100 or part thereof over $300,000
  - $500,001 to $750,000: $11,400 + $4.32 per $100 or part thereof over $500,000
  - $750,001 to $1,000,000: $22,200 + $5.90 per $100 or part thereof over $750,000
  - $1,000,001 to $1,455,000: $36,950 + $6.40 per $100 or part thereof over $1,000,000
  - More than $1,455,000: flat rate of $4.54 per $100 applied to total transaction value
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'AU_fsrevenueact0'

META = {
    'id': ID,
    'country': 'AU',
    'tax': 'ACT conveyance duty (non-commercial property)',
    'tax_year': '2026-27',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'transfer',
    'points': True,
    'currency': 'AUD',
    'url': 'https://www.revenue.act.gov.au/help-and-resources/calculators/calculate-your-conveyance-duty',
    'source_url': 'https://www.revenue.act.gov.au/site-configuration/calculators/apis/conveyance-duty-2026-27',
    'headings': {'4400': 'ACT conveyance duty (AUD)'},
    'families': [
        {
            'name': 'act_owner_occupier',
            'income_key': 'price',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'home',
                'region': 'ACT',
                'household': {'region': 'ACT'},
                'date': '2026-09-15',
                'first_home': False,
            },
        },
        {
            'name': 'act_non_owner_occupier',
            'income_key': 'price',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'investment',
                'region': 'ACT',
                'household': {'region': 'ACT'},
                'date': '2026-09-15',
                'first_home': False,
            },
        },
    ],
    'law_urls': [
        'https://www.revenue.act.gov.au/rates-and-property-charges/conveyance-duty-stamp-duty/conveyance-duty-for-non-commercial-property',
    ],
    'law_keywords': ['Duties Act 1999 (ACT)', 'DI2026-155', 'conveyance duty', 'owner occupier'],
}


def _units100(amount):
    return math.ceil(amount / 100.0)


def _duty_owner_occupier(price):
    if price <= 260000:
        return round(_units100(price) * 0.28, 2)
    if price <= 300000:
        return round(728.0 + _units100(price - 260000) * 2.20, 2)
    if price <= 500000:
        return round(1608.0 + _units100(price - 300000) * 3.40, 2)
    if price <= 750000:
        return round(8408.0 + _units100(price - 500000) * 4.32, 2)
    if price <= 1000000:
        return round(19208.0 + _units100(price - 750000) * 5.90, 2)
    if price <= 1455000:
        return round(33958.0 + _units100(price - 1000000) * 6.40, 2)
    return round(_units100(price) * 4.54, 2)


def _duty_non_owner_occupier(price):
    if price <= 200000:
        return round(_units100(price) * 1.20, 2)
    if price <= 300000:
        return round(2400.0 + _units100(price - 200000) * 2.20, 2)
    if price <= 500000:
        return round(4600.0 + _units100(price - 300000) * 3.40, 2)
    if price <= 750000:
        return round(11400.0 + _units100(price - 500000) * 4.32, 2)
    if price <= 1000000:
        return round(22200.0 + _units100(price - 750000) * 5.90, 2)
    if price <= 1455000:
        return round(36950.0 + _units100(price - 1000000) * 6.40, 2)
    return round(_units100(price) * 4.54, 2)


PRICES = [
    100000, 200000, 250000, 260000, 300000, 400000, 500000,
    650000, 750000, 900000, 1000000, 1250000, 1455000, 1500000, 2000000,
]

OWNER_EDGES = [260000, 300000, 500000, 750000, 1000000, 1455000]
NON_OWNER_EDGES = [200000, 300000, 500000, 750000, 1000000, 1455000]


def points():
    pts = []
    for fam, fn, edge_set in [
        (META['families'][0], _duty_owner_occupier, OWNER_EDGES),
        (META['families'][1], _duty_non_owner_occupier, NON_OWNER_EDGES),
    ]:
        for price in PRICES:
            case = dict(fam['case'])
            case['price'] = price
            pts.append(F.pt(fam['name'], case, price, {'4400': fn(price)}, edges=edge_set))
    return F.number(pts)


def extra_points():
    return []


def snap(x):
    return int(round(x / 100.0) * 100)


run = F.runner(ID, points)
