"""Victoria: State Revenue Office Victoria land tax calculator 2026 (JSON API).

case_kind household (4100).
2026 general rates (Land Tax Act 2005 (Vic), SRO Victoria 2024-2033 schedule):
  - < $50,000: Nil
  - $50,000 to < $100,000: $500
  - $100,000 to < $300,000: $975
  - $300,000 to < $600,000: $1,350 + 0.3% of amount > $300,000
  - $600,000 to < $1,000,000: $2,250 + 0.6% of amount > $600,000
  - $1,000,000 to < $1,800,000: $4,650 + 0.9% of amount > $1,000,000
  - $1,800,000 to < $3,000,000: $11,850 + 1.65% of amount > $1,800,000
  - >= $3,000,000: $31,650 + 2.65% of amount > $3,000,000
Absentee owner surcharge (+4% from $50,000+): $2,500 + 4% at $50k-$100k, etc.
"""
import json
import os
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'AU_ebusinesslandtax'
URL = 'https://www.e-business.sro.vic.gov.au/calculators/land-tax'
API = 'https://www.e-business.sro.vic.gov.au/calculatorservice/api/v1/land-tax/calculate'
EDGES = [50000, 100000, 300000, 600000, 1000000, 1800000, 3000000]
VALUES = [25000, 50000, 100000, 300000, 450000, 600000, 1000000, 1800000, 3000000, 4000000]

META = {
    'id': ID,
    'country': 'AU',
    'tax': 'Victoria land tax, State Revenue Office Victoria',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'json-api',
    'case_kind': 'household',
    'currency': 'AUD',
    'points': True,
    'headings': {
        '4100': 'Land tax payable (VIC), AUD',
    },
    'families': [
        {'name': 'vic_land_general'},
        {'name': 'vic_land_absentee'},
    ],
    'edges': EDGES,
    'law_urls': [
        'https://www.sro.vic.gov.au/rates-taxes-duties-and-levies/land-tax-current-rates',
    ],
    'law_keywords': [
        'Land Tax Act 2005',
        'land tax general rates',
        'absentee owner surcharge',
    ],
}

INPUTS = {
    'assessmentYear': '2026 (fixed)',
    'taxableValue': 'ext.assets[0].value (taxable land value, AUD)',
    'absenteeOwner': 'false (vic_land_general) or true (vic_land_absentee)',
}


def snap(x):
    return int(round(x))


def points():
    pts = []
    for fam, ab in (('vic_land_general', False), ('vic_land_absentee', True)):
        for v in VALUES:
            asset = {'kind': 'land', 'region': 'VIC', 'value': v}
            if ab:
                asset['foreignOwner'] = True
            case = {
                'region': 'VIC',
                'household': {'region': 'VIC'},
                'ext': {'assets': [asset]},
                'taxable_value': v,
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
