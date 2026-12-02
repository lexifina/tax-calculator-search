"""Victoria: State Revenue Office Victoria vacant residential land tax (VRLT) calculator 2026 (JSON API).

case_kind household (4100).
2026 VRLT rates (Land Tax Act 2005 (Vic), SRO Victoria current rates):
  - 1 year liable (vacant from 2025): 1% of capital improved value (CIV)
  - 2 consecutive years liable (vacant from 2024): 2% of CIV
  - 3+ consecutive years liable (vacant from 2023): 3% of CIV
  - Undeveloped residential land in metropolitan Melbourne (5+ years): 1% of CIV
  - No threshold.
"""
import json
import os
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'AU_ebusinessvacantland'
URL = 'https://www.e-business.sro.vic.gov.au/calculators/vacantland-tax'
API = 'https://www.e-business.sro.vic.gov.au/calculatorservice/api/v1/vacant-residential-land-tax/calculate'
VALUES = [500000, 1000000, 2500000]

META = {
    'id': ID,
    'country': 'AU',
    'tax': 'Victoria vacant residential land tax, State Revenue Office Victoria',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'json-api',
    'case_kind': 'household',
    'currency': 'AUD',
    'points': True,
    'headings': {
        '4100': 'Vacant residential land tax payable (VIC), AUD',
    },
    'families': [
        {'name': 'vic_vrlt_year1'},
        {'name': 'vic_vrlt_year2'},
        {'name': 'vic_vrlt_year3'},
        {'name': 'vic_vrlt_undeveloped'},
    ],
    'edges': [],
    'law_urls': [
        'https://www.sro.vic.gov.au/rates-taxes-duties-and-levies/vacant-residential-land-tax-rates',
    ],
    'law_keywords': [
        'vacant residential land tax',
        'capital improved value',
        '1%', '2%', '3%',
    ],
}

INPUTS = {
    'assessmentYear': '2026 (fixed)',
    'capitalImprovedValue': 'ext.assets[0].value (AUD)',
    'undeveloped': 'false or true (vic_vrlt_undeveloped)',
    'municipalityOfTaxableLand': '214 (BANYULE, metropolitan Melbourne)',
    'propertyVacantStartYear': '2025 (year 1), 2024 (year 2), 2023 (year 3)',
}


def snap(x):
    return int(round(x))


def points():
    pts = []
    specs = [
        ('vic_vrlt_year1', 2025, False),
        ('vic_vrlt_year2', 2024, False),
        ('vic_vrlt_year3', 2023, False),
        ('vic_vrlt_undeveloped', 2023, True),
    ]
    for fam, yr, undev in specs:
        for v in VALUES:
            case = {
                'region': 'VIC',
                'household': {'region': 'VIC'},
                'ext': {'assets': [{'kind': 'home', 'region': 'VIC', 'value': v, 'vacant': True}]},
                'capital_improved_value': v,
                'vacant_start_year': yr,
                'undeveloped': undev,
                'municipality': '214',
            }
            pts.append({
                'family': fam,
                'case': case,
                'amount': v,
                'edges': [],
            })
    return pts


def run(case):
    assets = (case.get('ext') or {}).get('assets') or []
    val = snap(case.get('capital_improved_value', assets[0]['value'] if assets else 0))
    yr = int(case.get('vacant_start_year', 2025))
    undev = bool(case.get('undeveloped', False))
    muni = str(case.get('municipality', '214'))
    params = {
        'assessmentYear': '2026',
        'capitalImprovedValue': str(val),
        'undeveloped': 'true' if undev else 'false',
        'municipalityOfTaxableLand': muni,
        'propertyVacantStartYear': str(yr),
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
