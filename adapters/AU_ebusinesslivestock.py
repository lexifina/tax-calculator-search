"""Victoria (AU): State Revenue Office Victoria Livestock Duty Calculator 2026 (JSON API).
GET https://www.e-business.sro.vic.gov.au/calculatorservice/api/v1/livestock-duty/calculate
Model gap: AU model does not currently model Victorian Duties Act 2000 Ch. 6 livestock duty.
"""
import json, os, sys, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'AU_ebusinesslivestock'
URL = 'https://www.e-business.sro.vic.gov.au/calculators/livestock-duty'
API = 'https://www.e-business.sro.vic.gov.au/calculatorservice/api/v1/livestock-duty/calculate'
HEAD_KEY = '4400:Livestock duty (VIC)'

META = {
    'id': ID,
    'country': 'AU',
    'tax': 'Victoria livestock duty, State Revenue Office Victoria',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'json-api',
    'case_kind': 'supply',
    'currency': 'AUD',
    'headings': {HEAD_KEY: 'Victoria livestock duty, AUD'},
    'families': [
        {
            'name': 'cattle_10head',
            'income_key': 'net',
            'case': {'kind': 'supply', 'good': 'other', 'region': 'VIC', 'livestockType': 'CATTLE', 'secondaryType': 'CATTLE', 'heads': 10},
        },
        {
            'name': 'cattle_1head',
            'income_key': 'net',
            'case': {'kind': 'supply', 'good': 'other', 'region': 'VIC', 'livestockType': 'CATTLE', 'secondaryType': 'CATTLE', 'heads': 1},
        },
        {
            'name': 'cattle_carcass_10',
            'income_key': 'net',
            'case': {'kind': 'supply', 'good': 'other', 'region': 'VIC', 'livestockType': 'CATTLE', 'secondaryType': 'CATTLE_CARCASS', 'heads': 10},
        },
    ],
    'range': [500, 100000],
    'step': 5000,
    'law_urls': [URL, 'https://www.sro.vic.gov.au/livestock-duty'],
    'law_keywords': ['Livestock duty', 'Duties Act 2000', 'Victoria'],
}

INPUTS = {
    'livestockType': 'CATTLE (cattle / carcass)',
    'secondaryType': 'CATTLE or CATTLE_CARCASS',
    'primaryValue': 'heads (number of head/carcasses)',
    'secondaryValue': 'net (total sale price excl. GST, AUD)',
}


def snap(x):
    return int(round(x))


def run(case):
    net = snap(case['net'])
    lt = case.get('livestockType', 'CATTLE')
    st_type = case.get('secondaryType', 'CATTLE')
    heads = int(case.get('heads', 10))
    params = {
        'livestockType': lt,
        'secondaryType': st_type,
        'primaryValue': str(heads),
        'secondaryValue': str(net),
    }
    req_url = API + '?' + urllib.parse.urlencode(params)

    def get():
        st, b = fetch(req_url, 'GET', headers={'Accept': 'application/json'})
        if st != 200:
            raise FetchError('HTTP %s: %s' % (st, str(b)[:120]))
        return b

    def parse(b):
        data = json.loads(b)
        if 'duty' not in data:
            raise FetchError('missing duty in response: %s' % str(data)[:120])
        return {HEAD_KEY: round(float(data['duty']), 2)}

    return cached(ID, params, get, parse)
