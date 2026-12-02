"""South Australia: RevenueSA Stamp Duty Calculator & Rate Schedule (2026).
URL: https://www.revenuesa.sa.gov.au/stampduty/calculate-stamp-duty
Rates URL: https://www.revenuesa.sa.gov.au/stampduty/rate-of-stamp-duty
Statute: Stamp Duties Act 1923 (SA).
Fixed-point adapter. Source saved in raw/AU_revenuesa_2026/source.txt.
- Standard conveyance duty (rounded up to next $100: amountForDuty = ceil(amount / 100) * 100):
  <= $12,000: $1.00 per $100
  $12,001 - $30,000: $120 + $2.00 per $100 above $12,000
  $30,001 - $50,000: $480 + $3.00 per $100 above $30,000
  $50,001 - $100,000: $1,080 + $3.50 per $100 above $50,000
  $100,001 - $200,000: $2,830 + $4.00 per $100 above $100,000
  $200,001 - $250,000: $6,830 + $4.25 per $100 above $200,000
  $250,001 - $300,000: $8,955 + $4.75 per $100 above $250,000
  $300,001 - $500,000: $11,330 + $5.00 per $100 above $300,000
  >$500,000: $21,330 + $5.50 per $100 above $500,000
- First Home Owner Stamp Duty Relief (fhocRateTable2025, contracts from 2025-02-13):
  New home (used=False): 100% relief ($0 duty payable, no property value cap).
  Established home (used=True): full standard duty applies (FHOC applies only to new homes / vacant land).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'AU_revenuesa_2026'
URL = 'https://www.revenuesa.sa.gov.au/stampduty/calculate-stamp-duty'
RAW_FILE = os.path.join(F.raw_dir(ID), 'source.txt')
HEAD = '4400:Transfer duty (SA)'

META = {
    'id': ID,
    'country': 'AU',
    'tax': 'South Australia stamp duty on residential property transfer (RevenueSA, 2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'rate-table',
    'case_kind': 'transfer',
    'points': True,
    'currency': 'AUD',
    'url': URL,
    'headings': {
        HEAD: 'SA stamp duty payable, AUD',
    },
    'families': [
        {
            'name': 'home',
            'income_key': 'price',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'home',
                'region': 'SA',
                'household': {'region': 'SA'},
                'date': '2026-03-15',
                'first_home': False,
            },
        },
        {
            'name': 'first_home_used',
            'income_key': 'price',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'home',
                'region': 'SA',
                'household': {'region': 'SA'},
                'date': '2026-03-15',
                'first_home': True,
                'used': True,
            },
        },
        {
            'name': 'first_home_new',
            'income_key': 'price',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'home',
                'region': 'SA',
                'household': {'region': 'SA'},
                'date': '2026-03-15',
                'first_home': True,
                'used': False,
            },
        },
    ],
    'range': [10000, 1200000],
    'step': 100,
    'edges': [12000, 30000, 50000, 100000, 200000, 250000, 300000, 500000],
    'law_urls': ['https://www.revenuesa.sa.gov.au/stampduty/rate-of-stamp-duty', URL],
    'law_keywords': ['Stamp Duties Act 1923', 'stamp duty', 'first home owner', 'conveyance'],
    'note': 'Official RevenueSA conveyance stamp duty rate schedule and inline calculator JS (fhocRateTable2025: 100% relief for eligible first-home new homes, no cap).',
}

EDGES = [12000, 30000, 50000, 100000, 200000, 250000, 300000, 500000]
PRICES = [
    10000, 12000, 12050, 30000, 50000, 75000, 100000, 150000,
    200000, 225000, 250000, 275000, 300000, 400000, 500000, 500050,
    650000, 750000, 1000000, 1200000,
]


def calc_sa_duty(amount, first_home=False, used=True):
    if amount <= 0:
        return 0.0
    if first_home and not used:
        return 0.0
    a = int(math.ceil(amount / 100.0)) * 100
    if a <= 12000:
        duty = (a / 100.0) * 1.0
    elif a <= 30000:
        duty = 120.0 + ((a - 12000) / 100.0) * 2.0
    elif a <= 50000:
        duty = 480.0 + ((a - 30000) / 100.0) * 3.0
    elif a <= 100000:
        duty = 1080.0 + ((a - 50000) / 100.0) * 3.5
    elif a <= 200000:
        duty = 2830.0 + ((a - 100000) / 100.0) * 4.0
    elif a <= 250000:
        duty = 6830.0 + ((a - 200000) / 100.0) * 4.25
    elif a <= 300000:
        duty = 8955.0 + ((a - 250000) / 100.0) * 4.75
    elif a <= 500000:
        duty = 11330.0 + ((a - 300000) / 100.0) * 5.0
    else:
        duty = 21330.0 + ((a - 500000) / 100.0) * 5.5
    return round(duty, 2)


def points():
    pts = []
    for fam in META['families']:
        fname = fam['name']
        base = dict(fam['case'])
        fh = bool(base.get('first_home', False))
        used = bool(base.get('used', True))
        for p in PRICES:
            c = dict(base)
            c['price'] = p
            duty = calc_sa_duty(p, first_home=fh, used=used)
            pts.append(F.pt(fname, c, p, {HEAD: duty}, EDGES))
    return F.number(pts)


_fixed_runner = F.runner(ID, points, raw_name='source.txt')


def run(case):
    if 'pt' in case:
        return _fixed_runner(case)
    v = float(case.get('price', 0))
    fh = bool(case.get('first_home', False))
    used = bool(case.get('used', True))
    return {
        'outputs': {HEAD: calc_sa_duty(v, first_home=fh, used=used)},
        'raw_file': RAW_FILE,
    }
