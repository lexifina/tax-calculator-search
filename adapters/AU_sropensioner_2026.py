"""Victoria: State Revenue Office Victoria pensioner land transfer duty concession calculator (JSON API).
case_kind transfer (4400).
Calculates Victorian land transfer duty with pensioner concession for established homes up to $750,000."""
import os, sys, json, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'AU_sropensioner_2026'
URL = 'https://www.e-business.sro.vic.gov.au/calculatorservice/api/v1/pensioner-duty-concession/calculate'
META = {
    'id': ID,
    'country': 'AU',
    'tax': 'Victoria pensioner land transfer duty concession, State Revenue Office Victoria',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'json-api',
    'case_kind': 'transfer',
    'currency': 'AUD',
    'headings': {'4400': 'Land transfer duty (pensioner concession), AUD'},
    'families': [
        {
            'name': 'pensioner_ppr_established',
            'income_key': 'price',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'home',
                'pensioner': True,
                'ppr': True,
                'record': {'pensionerConcessionCard': True},
                'region': 'VIC',
                'date': '2026-07-15',
            },
        },
    ],
    'range': [100000, 750000],
    'step': 1,
    'edges': [600000, 750000],
    'law_urls': [
        'https://www.sro.vic.gov.au/buying-property/land-transfer-stamp-duty/concessions-exemptions-and-waivers/pensioner-and-concession-cardholder-duty-reduction',
        'https://www.sro.vic.gov.au/buying-property/land-transfer-stamp-duty/concessions-exemptions-and-waivers/pensioner-and-concession-cardholder-duty-reduction/pensioner-land-transfer-stamp-duty-calculator',
    ],
    'law_keywords': ['Duties Act 2000', 'pensioner concession', 'dutiable value', 'land transfer duty'],
}

INPUTS = {
    'primaryValue': 'price (purchases[].price)',
    'contractDate (dd/MM/yyyy)': 'case.date',
    'purchaseType': 'EXISTING_HOME (fixed)',
    'propertyEstablishmentType': 'ESTABLISHED_HOME (fixed)',
    'buyer1PPR': 'true (case.ppr)',
    'buyer1Pensioner': 'true (case.pensioner)',
    'buyer1Foreigner': 'case.non_resident',
    'multipleBuyers': 'false (fixed)',
    'buyer1Interest': '100 (fixed)',
    'buyer2PPR': 'false (fixed)',
    'buyer2Pensioner': 'false (fixed)',
    'buyer2Foreigner': 'false (fixed)',
    'secondaryValue': '0 (fixed)',
}


def snap(x):
    return int(round(x))


def run(case):
    dt = case.get('date', '2026-07-15')
    if '-' in dt:
        parts = dt.split('-')
        date_str = f"{parts[2]}/{parts[1]}/{parts[0]}"
    else:
        date_str = dt
    price = snap(case['price'])
    foreign = 'true' if case.get('non_resident') else 'false'
    ppr = 'false' if case.get('ppr') is False else 'true'
    pensioner = 'false' if case.get('pensioner') is False else 'true'

    params = {
        'primaryValue': str(price),
        'secondaryValue': '0',
        'purchaseType': 'EXISTING_HOME',
        'propertyEstablishmentType': 'ESTABLISHED_HOME',
        'buyer1PPR': ppr,
        'buyer1Pensioner': pensioner,
        'buyer1Foreigner': foreign,
        'multipleBuyers': 'false',
        'buyer1Interest': '100',
        'buyer2PPR': 'false',
        'buyer2Pensioner': 'false',
        'buyer2Foreigner': 'false',
        'contractDate': date_str,
    }
    req_url = URL + '?' + urllib.parse.urlencode(params)

    def get():
        st, b = fetch(req_url, 'GET')
        if st != 200:
            raise FetchError('HTTP %s: %s' % (st, b[:120]))
        return b

    def parse(b):
        data = json.loads(b)
        if 'duty' not in data or data['duty'] is None:
            raise FetchError('no duty in response: %s' % str(data)[:120])
        return {'4400': round(float(data['duty']), 2)}

    return cached(ID, params, get, parse)
