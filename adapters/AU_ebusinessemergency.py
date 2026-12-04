"""Victoria: Emergency Services and Volunteers Fund (ESVF) calculator (SRO Victoria JSON API).

case_kind household (4100: recurrent taxes on immovable property).
Official 2026-27 rates (https://www.sro.vic.gov.au/about-us/rates-and-statistics/current-rates/emergency-services-and-volunteers-fund-current-rates):
  Fixed charges: Residential $139, Non-residential $282
  Variable rates per $1,000 CIV:
    - Residential (PPR-R): 17.3c (0.000173), minus $50 concession if eligible Pensioner Concession Card (PPR)
    - Commercial (PPR-C): 133c (0.001330)
    - Industrial (PPR-I): 133c (0.001330)
    - Primary production (PPR-P): 28.7c (0.000287)
    - Public benefit (PPR-B): 5.7c (0.000057)
"""
import os
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'AU_ebusinessemergency'
URL = 'https://www.e-business.sro.vic.gov.au/calculators/emergency-services-and-volunteers-fund'
API_URL = 'https://www.e-business.sro.vic.gov.au/calculatorservice/api/v1/emergency-services-and-volunteers-fund/calculate'
VALUES = [250000, 500000, 1000000, 2500000]

META = {
    'id': ID,
    'country': 'AU',
    'tax': 'Victoria Emergency Services and Volunteers Fund (ESVF), SRO Victoria',
    'tax_year': '2026-27',
    'model_year': 2026,
    'url': URL,
    'kind': 'json-api',
    'case_kind': 'household',
    'currency': 'AUD',
    'points': True,
    'headings': {
        '4100': 'Victoria Emergency Services and Volunteers Fund contribution, AUD',
    },
    'families': [
        {'name': 'vic_esvf_residential'},
        {'name': 'vic_esvf_residential_concession'},
        {'name': 'vic_esvf_commercial'},
        {'name': 'vic_esvf_industrial'},
        {'name': 'vic_esvf_primary_production'},
        {'name': 'vic_esvf_public_benefit'},
    ],
    'edges': [],
    'law_urls': [
        'https://www.sro.vic.gov.au/about-us/rates-and-statistics/current-rates/emergency-services-and-volunteers-fund-current-rates',
        'https://www.sro.vic.gov.au/owning-property/emergency-services-and-volunteers-fund/emergency-services-and-volunteers-fund-calculations-and-discounts',
    ],
    'law_keywords': [
        'Emergency Services and Volunteers Fund',
        'capital improved value',
        'fixed charge',
        'variable rate',
    ],
}

INPUTS = {
    'financialYear': '2026/2027 (fixed)',
    'classificationCode': 'PPR-R | PPR-C | PPR-I | PPR-P | PPR-B',
    'capitalImproved': 'ext.assets[0].capitalImprovedValue (capital improved value, AUD)',
    'landUseClass': 'ext.assets[0].landUseClass (residential|commercial|industrial|primaryProduction|publicBenefit)',
    'havePensionerConcessionCard': 'true for vic_esvf_residential_concession else false',
    'eligibleForEsvf': 'false (volunteer rebate not claimed)',
    'ppr': 'true for residential/concession else false',
}


def snap(x):
    return int(round(x))


def points():
    specs = [
        ('vic_esvf_residential', 'PPR-R', False, True, 'residential'),
        ('vic_esvf_residential_concession', 'PPR-R', True, True, 'residential'),
        ('vic_esvf_commercial', 'PPR-C', False, False, 'commercial'),
        ('vic_esvf_industrial', 'PPR-I', False, False, 'industrial'),
        ('vic_esvf_primary_production', 'PPR-P', False, False, 'primaryProduction'),
        ('vic_esvf_public_benefit', 'PPR-B', False, False, 'publicBenefit'),
    ]
    pts = []
    for fam, code, pcc, ppr, lcls in specs:
        for v in VALUES:
            asset = {
                'kind': 'land',
                'region': 'VIC',
                'capitalImprovedValue': v,
                'landUseClass': lcls,
            }
            if pcc:
                asset['pensionerConcessionCard'] = True
                asset['ppr'] = ppr
            case = {
                'region': 'VIC',
                'household': {'region': 'VIC'},
                'ext': {'assets': [asset]},
                'classification_code': code,
                'capital_improved': v,
                'pensioner_concession': pcc,
                'ppr': ppr,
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
    civ = snap(case.get('capital_improved', assets[0].get('capitalImprovedValue', assets[0].get('value', 0)) if assets else 0))
    code = case.get('classification_code', 'PPR-R')
    pcc = 'true' if case.get('pensioner_concession') else 'false'
    ppr = 'true' if case.get('ppr', code == 'PPR-R') else 'false'
    params = {
        'financialYear': '2026/2027',
        'classificationCode': code,
        'capitalImproved': str(civ),
        'havePensionerConcessionCard': pcc,
        'eligibleForEsvf': 'false',
        'ppr': ppr,
    }
    req_url = API_URL + '?' + urllib.parse.urlencode(params)

    def get():
        st, b = fetch(req_url, 'GET')
        if st != 200:
            raise FetchError('HTTP %s: %s' % (st, b[:120]))
        return b

    def parse(b):
        txt = b.decode('utf-8', 'ignore').strip().strip('"')
        try:
            val = float(txt)
        except ValueError:
            raise FetchError('unexpected ESVF response: %s' % txt[:120])
        return {'4100': round(val, 2)}

    return cached(ID, params, get, parse)
