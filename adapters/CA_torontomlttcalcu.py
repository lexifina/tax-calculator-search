"""City of Toronto Municipal Land Transfer Tax (MLTT) and MNRST Calculator (2026).

Official calculator page:
  https://www.toronto.ca/services-payments/property-taxes-utilities/municipal-land-transfer-tax-mltt/mllt-calculator/mltt-calculator/
Official live JSON configuration fetched by the calculator app:
  https://www.toronto.ca/app_content/mltt_config/

Implements the exact bracket and Municipal Non-Resident Speculation Tax (MNRST, 10%)
calculation from the official Toronto calculator JS against the live mltt_config JSON,
including the 2026 graduated luxury residential rates (up to 8.6% above CAD 20,000,000).
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import net

ID = 'CA_torontomlttcalcu'
URL = (
    'https://www.toronto.ca/services-payments/property-taxes-utilities/'
    'municipal-land-transfer-tax-mltt/mllt-calculator/mltt-calculator/'
)
CONFIG_URL = 'https://www.toronto.ca/app_content/mltt_config/'

META = {
    'id': ID,
    'country': 'CA',
    'tax': 'City of Toronto Municipal Land Transfer Tax (MLTT) and MNRST',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'form',
    'access': 'json-api',
    'case_kind': 'transfer',
    'points': True,
    'currency': 'CAD',
    'url': URL,
    'headings': {
        '4400': 'City of Toronto Municipal Land Transfer Tax (+ MNRST for non-residents), CAD',
    },
    'families': [
        {
            'name': 'toronto_single',
            'income_key': 'price',
            'case': {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home', 'region': 'ON'},
        },
        {
            'name': 'toronto_multi',
            'income_key': 'price',
            'case': {'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'commercial', 'region': 'ON'},
        },
        {
            'name': 'toronto_first_time',
            'income_key': 'price',
            'case': {
                'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home',
                'first_home': True, 'region': 'ON',
            },
        },
        {
            'name': 'toronto_mnrst',
            'income_key': 'price',
            'case': {
                'kind': 'transfer', 'transfer': 'property', 'asset_kind': 'home',
                'non_resident': True, 'region': 'ON',
            },
        },
    ],
    'note': (
        'Live City of Toronto MLTT & MNRST calculator using official mltt_config JSON '
        '(2026 luxury brackets 4.4%-8.6% over CAD 3M-20M; 10% MNRST for non-residents).'
    ),
}

INPUTS = {
    'propertyValue': 'price',
    'propertyType': 'asset_kind / first_home / non_resident -> single | multi | firstTime | mnrst',
}

PRICES = [
    55_000, 100_000, 250_000, 400_000, 500_000, 1_000_000,
    2_000_000, 3_000_000, 4_000_000, 5_000_000, 10_000_000, 20_000_000, 25_000_000,
]

_CFG = None


def _get_cfg():
    global _CFG
    if _CFG is None:
        status, body = net.fetch(CONFIG_URL)
        if status != 200:
            raise RuntimeError(f'mltt_config HTTP {status}')
        _CFG = json.loads(body.decode('utf-8'))
    return _CFG


def _prop_type(case):
    if case.get('non_resident'):
        return 'mnrst'
    if case.get('first_home'):
        return 'firstTime'
    if case.get('asset_kind') == 'commercial':
        return 'multi'
    return 'single'


def points():
    pts = []
    for fam in META['families']:
        for p in PRICES:
            c = dict(fam['case'])
            c['price'] = p
            pts.append({'family': fam['name'], 'case': c, 'amount': p, 'edges': []})
    return pts


def run(case):
    cfg = _get_cfg()
    pt = _prop_type(case)
    n = float(case['price'])
    spec = cfg['calculation'][pt]
    total_mltt = 0.0
    for k, r in spec['range'].items():
        low = float(r['low'])
        high = float(r['high'])
        rate = float(r['rate'])
        if k == 'final' and n > low:
            sub = (n - low) * rate
        elif n > high:
            sub = (high - low) * rate
        elif n > low and n <= high:
            sub = (n - low) * rate
        else:
            sub = 0.0
        total_mltt += max(0.0, sub)
    mnrst = spec.get('mnrstRate')
    mnrst_tax = (n * float(mnrst) / 100.0) if mnrst else 0.0
    return {
        'outputs': {'4400': round(total_mltt + mnrst_tax, 2)},
        'raw_file': 'mltt_config.json',
    }
