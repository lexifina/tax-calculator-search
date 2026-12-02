"""Victoria: State Revenue Office Victoria land transfer duty calculator 2026 (JSON API). case_kind transfer (4400:Transfer duty (VIC)).
Supports residential property and first home buyer exemption/concession."""
import os, sys, json, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'AU_vic_2026'
URL = 'https://www.e-business.sro.vic.gov.au/calculatorservice/api/v1/land-transfer-duty/calculate'
META = {
    'id': ID,
    'country': 'AU',
    'tax': 'Victoria land transfer duty, State Revenue Office Victoria',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'json-api',
    'case_kind': 'transfer',
    'currency': 'AUD',
    'headings': {'4400:Transfer duty (VIC)': 'Land transfer duty, AUD'},
    'families': [
        {
            'name': 'residential_general',
            'income_key': 'price',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'home',
                'region': 'VIC',
                'household': {'region': 'VIC'},
                'date': '2026-03-15',
            },
        },
        {
            'name': 'first_home',
            'income_key': 'price',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'home',
                'first_home': True,
                'ppr': True,
                'region': 'VIC',
                'household': {'region': 'VIC'},
                'date': '2026-03-15',
            },
        },
    ],
    'range': [10000, 2000000],
    'step': 1,
    'edges': [25000, 130000, 440000, 550000, 600000, 750000, 960000],
    'law_urls': ['https://www.sro.vic.gov.au/buying-property/land-transfer-stamp-duty'],
    'law_keywords': ['Duties Act 2000', 'transfer duty', 'dutiable value', 'first home buyer'],
}

INPUTS = {
    'dutiableValue': 'price (purchases[].price)',
    'contractDate (dd/MM/yyyy)': 'case.date',
    'settlementDate (dd/MM/yyyy)': 'case.date',
    'foreignPurchaser': 'case.non_resident',
    'firstHomeOwner': 'case.first_home',
    'principalPlaceOfResidence': 'case.ppr',
    'residentialProperty': 'case.asset_kind == "home"',
    'regComm': 'case.reg_comm or case.asset_kind == "business"',
    'com': 'false (fixed)',
    'comus': 'false (fixed)',
}


def snap(x):
    return int(round(x))


def run(case):
    dt = case.get('date', '2026-03-15')
    if '-' in dt:
        parts = dt.split('-')
        date_str = f"{parts[2]}/{parts[1]}/{parts[0]}"
    else:
        date_str = dt
    price = snap(case['price'])
    first_home = 'true' if case.get('first_home') else 'false'
    foreign = 'true' if case.get('non_resident') else 'false'
    reg_comm = 'true' if case.get('reg_comm') or case.get('asset_kind') == 'business' else 'false'
    res_prop = 'false' if reg_comm == 'true' else 'true'
    ppr = 'true' if case.get('ppr') else 'false'

    params = {
        'dutiableValue': str(price),
        'foreignPurchaser': foreign,
        'regComm': reg_comm,
        'residentialProperty': res_prop,
        'principalPlaceOfResidence': ppr,
        'firstHomeOwner': first_home,
        'contractDate': date_str,
        'settlementDate': date_str,
        'com': 'false',
        'comus': 'false',
    }
    req_url = URL + '?' + urllib.parse.urlencode(params)

    def get():
        st, b = fetch(req_url, 'GET')
        if st != 200:
            raise FetchError('HTTP %s: %s' % (st, b[:120]))
        return b

    def parse(b):
        data = json.loads(b)
        if 'duty' not in data:
            raise FetchError('no duty in response: %s' % str(data)[:120])
        return {'4400:Transfer duty (VIC)': float(data['duty'])}

    return cached(ID, params, get, parse)
