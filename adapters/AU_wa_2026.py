"""Western Australia: Department of Treasury and Finance Transfer Duty Assessment (2026).
URL: https://www.wa.gov.au/organisation/department-of-treasury-and-finance/transfer-duty-assessment
Statute: Duties Act 2008 (WA).
Fixed-point adapter. Source saved in raw/AU_wa_2026/source.txt.
Rates in force 2026:
- General rate (per $100 or part thereof):
  $0 - $120,000: $1.90
  $120,001 - $150,000: $2,280 + $2.85 above $120,000
  $150,001 - $360,000: $3,135 + $3.80 above $150,000
  $360,001 - $725,000: $11,115 + $4.75 above $360,000
  $725,001+: $28,453 + $5.15 above $725,000
- Concessional rate (principal place of residence, total value <= $200,000):
  $0 - $120,000: $1.50 per $100 or part thereof
  $120,001 - $200,000: $1,800 + $4.04 per $100 or part thereof above $120,000
  >$200,000: General rate
- First home owner rate (home):
  Between 21 March 2025 and 6 May 2026 (Metropolitan and Peel):
    $0 - $500,000: $0; $500,001 - $700,000: $13.63 per $100 or part thereof above $500,000; $700,001+: General rate
  From 7 May 2026:
    $0 - $600,000: $0; $600,001 - $800,000: $16.15 per $100 or part thereof above $600,000; $800,001+: General rate
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'AU_wa_2026'
URL = 'https://www.wa.gov.au/organisation/department-of-treasury-and-finance/transfer-duty-assessment'
RAW_FILE = os.path.join(F.raw_dir(ID), 'source.txt')
HEAD = '4400:Transfer duty (WA)'

META = {
    'id': ID,
    'country': 'AU',
    'tax': 'Western Australia transfer duty (Department of Treasury and Finance, 2026)',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'rate-table',
    'case_kind': 'transfer',
    'points': True,
    'currency': 'AUD',
    'url': URL,
    'headings': {
        HEAD: 'WA transfer duty payable, AUD',
    },
    'families': [
        {
            'name': 'home',
            'income_key': 'price',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'home',
                'region': 'WA',
                'household': {'region': 'WA'},
                'date': '2026-03-15',
                'first_home': False,
            },
        },
        {
            'name': 'first_home_pre_may2026',
            'income_key': 'price',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'home',
                'region': 'WA',
                'household': {'region': 'WA'},
                'date': '2026-03-15',
                'first_home': True,
                'used': True,
            },
        },
        {
            'name': 'first_home_may2026',
            'income_key': 'price',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'home',
                'region': 'WA',
                'household': {'region': 'WA'},
                'date': '2026-06-15',
                'first_home': True,
                'used': True,
            },
        },
    ],
    'range': [50000, 1000000],
    'step': 100,
    'edges': [120000, 150000, 200000, 360000, 500000, 600000, 700000, 725000, 800000],
    'law_urls': [URL],
    'law_keywords': ['Duties Act 2008', 'transfer duty', 'concessional rate', 'first home owner rate'],
    'note': 'Official WA Department of Treasury and Finance transfer duty rate schedules (general, concessional, first home owner pre/post 7 May 2026).',
}

EDGES = [120000, 150000, 200000, 360000, 500000, 600000, 700000, 725000, 800000]
PRICES = [
    50000, 100000, 120000, 120050, 150000, 150050, 200000, 200050,
    300000, 360000, 450000, 500000, 500050, 600000, 600050, 700000,
    700050, 725000, 800000, 800050, 1000000,
]


def _units(excess):
    return int(math.ceil(excess / 100.0)) if excess > 0 else 0


def calc_general(v):
    if v <= 0:
        return 0.0
    if v <= 120000:
        return round(_units(v) * 1.90, 2)
    if v <= 150000:
        return round(2280.0 + _units(v - 120000) * 2.85, 2)
    if v <= 360000:
        return round(3135.0 + _units(v - 150000) * 3.80, 2)
    if v <= 725000:
        return round(11115.0 + _units(v - 360000) * 4.75, 2)
    return round(28453.0 + _units(v - 725000) * 5.15, 2)


def calc_wa_duty(v, first_home=False, date='2026-03-15'):
    if v <= 0:
        return 0.0
    if first_home:
        if date >= '2026-05-07':
            if v <= 600000:
                return 0.0
            if v <= 800000:
                return round(_units(v - 600000) * 16.15, 2)
            return calc_general(v)
        else:
            if v <= 500000:
                return 0.0
            if v <= 700000:
                return round(_units(v - 500000) * 13.63, 2)
            return calc_general(v)
    if v <= 200000:
        if v <= 120000:
            return round(_units(v) * 1.50, 2)
        return round(1800.0 + _units(v - 120000) * 4.04, 2)
    return calc_general(v)


def points():
    pts = []
    for fam in META['families']:
        fname = fam['name']
        base = dict(fam['case'])
        fh = bool(base.get('first_home', False))
        dt = base.get('date', '2026-03-15')
        for p in PRICES:
            c = dict(base)
            c['price'] = p
            duty = calc_wa_duty(p, first_home=fh, date=dt)
            pts.append(F.pt(fname, c, p, {HEAD: duty}, EDGES))
    return F.number(pts)


_fixed_runner = F.runner(ID, points, raw_name='source.txt')


def run(case):
    if 'pt' in case:
        return _fixed_runner(case)
    v = float(case.get('price', 0))
    fh = bool(case.get('first_home', False))
    dt = str(case.get('date', '2026-03-15'))
    return {
        'outputs': {HEAD: calc_wa_duty(v, first_home=fh, date=dt)},
        'raw_file': RAW_FILE,
    }
