"""Victoria land tax trust calculator (State Revenue Office Victoria) -> OECD 4100.

Live JSON GET API at
https://www.e-business.sro.vic.gov.au/calculatorservice/api/v1/trust-land-tax/calculate
(same calculatorservice host as AU_ebusinesslandtax, trust surcharge rates,
Land Tax Act 2005 (Vic), Schedule 1 Part 2, 2026 assessment year).
"""
import json
import os
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'AU_ebusinesstrustland'
URL = 'https://www.e-business.sro.vic.gov.au/calculators/trust-land-tax'
API = 'https://www.e-business.sro.vic.gov.au/calculatorservice/api/v1/trust-land-tax/calculate'

EDGES = [25000, 50000, 100000, 250000, 600000, 1000000, 1800000, 3000000]
VALUES = [
    15000, 25000, 40000, 50000, 75000, 100000, 200000, 250000,
    400000, 600000, 800000, 1000000, 1400000, 1800000, 2400000,
    3000000, 4000000,
]

META = {
    'id': ID,
    'country': 'AU',
    'tax': 'Victoria land tax (trust surcharge), State Revenue Office Victoria',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'json-api',
    'case_kind': 'household',
    'currency': 'AUD',
    'points': True,
    'headings': {
        '4100': 'Land tax payable (VIC trust), AUD',
    },
    'families': [
        {'name': 'vic_land_trust'},
        {'name': 'vic_land_trust_absentee'},
    ],
    'edges': EDGES,
    'law_urls': [
        'https://www.sro.vic.gov.au/about-us/rates-and-statistics/current-rates/land-tax-current-rates',
    ],
    'law_keywords': [
        'Land Tax Act 2005',
        'land tax trust surcharge rates',
        'absentee owner surcharge',
    ],
}

INPUTS = {
    'assessmentYear': '2026 (fixed)',
    'taxableValue': 'ext.assets[0].value (taxable land value, AUD)',
    'absenteeOwner': 'false (vic_land_trust) or true (vic_land_trust_absentee)',
}


def snap(x):
    return int(round(x))


def points():
    pts = []
    for fam, ab in (('vic_land_trust', False), ('vic_land_trust_absentee', True)):
        for v in VALUES:
            case = {
                'region': 'VIC',
                'household': {'region': 'VIC'},
                'ext': {'assets': [{'kind': 'land', 'region': 'VIC', 'value': v, 'ownerKind': 'trust', **({'foreignOwner': True} if ab else {})}]},
                'taxable_value': v,
                'owner_kind': 'trust',
                'absentee_owner': ab,
            }
            if ab:
                case['adults'] = [{'nonResident': True}]
            pts.append({
                'family': fam,
                'case': case,
                'amount': v,
                'edges': EDGES,
            })
    return pts


def run(case):
    assets = (case.get('ext') or {}).get('assets') or []
    val = snap(case.get('taxable_value', assets[0]['value'] if assets else 0))
    ab = bool(case.get('absentee_owner', False))
    params = {
        'taxableValue': str(val),
        'absenteeOwner': 'true' if ab else 'false',
        'assessmentYear': '2026',
    }
    full_url = API + '?' + urllib.parse.urlencode(params)

    def get():
        st, b = fetch(full_url)
        if st != 200:
            raise FetchError('HTTP %s' % st)
        return b

    def parse(b):
        d = json.loads(b)
        if 'taxAmount' not in d:
            raise FetchError('missing taxAmount: %s' % str(d)[:160])
        return {'4100': float(d['taxAmount'])}

    return cached(ID, params, get, parse)
