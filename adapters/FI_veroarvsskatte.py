"""Finland: Vero (Finnish Tax Administration) inheritance tax calculator (arvsskatteräknaren / perintöverolaskuri).
case_kind transfer (4300).
Computes inheritance tax for Class 1 (close relatives: child, spouse, etc.) and Class 2 (other relatives: siblings, etc.)."""
import os, sys, json, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'FI_veroarvsskatte'
URL = 'https://www.vero.fi/api/calculate/inheritancetax'
PAGE_URL = 'https://www.vero.fi/sv/privatpersoner/egendom/arv/arvsskatteraknaren/'

META = {
    'id': ID,
    'country': 'FI',
    'tax': 'Finland Vero inheritance tax (perintövero / arvsskatt)',
    'tax_year': '2025',
    'model_year': 2025,
    'url': PAGE_URL,
    'kind': 'json-api',
    'case_kind': 'transfer',
    'currency': 'EUR',
    'headings': {'4300': 'Perintövero (Inheritance tax, EUR)'},
    'families': [
        {
            'name': 'child_class1',
            'income_key': 'amount',
            'case': {
                'kind': 'transfer',
                'transfer': 'inheritance',
                'relation': 'child',
                'asset_kind': 'other',
                'date': '2025-06-01',
            },
        },
        {
            'name': 'sibling_class2',
            'income_key': 'amount',
            'case': {
                'kind': 'transfer',
                'transfer': 'inheritance',
                'relation': 'sibling',
                'asset_kind': 'other',
                'date': '2025-06-01',
            },
        },
        {
            'name': 'spouse_class1',
            'income_key': 'amount',
            'case': {
                'kind': 'transfer',
                'transfer': 'inheritance',
                'relation': 'spouse',
                'asset_kind': 'other',
                'date': '2025-06-01',
            },
        },
    ],
    'range': [20000, 2000000],
    'step': 5000,
    'edges': [20000, 40000, 60000, 110000, 200000, 1000000],
    'law_urls': ['https://www.finlex.fi/fi/laki/ajantasa/1940/19400378'],
    'law_keywords': ['Perintö- ja lahjaverolaki', '378/1940', 'perintövero', 'veroluokka'],
}

INPUTS = {
    'value': 'amount (value of inheritance share in EUR)',
    'year': '2025 (tax year)',
    'deductionType': 'Spouse if relation == "spouse" else None',
    'relation': 'relation (child, spouse: Class 1; sibling: Class 2)',
}


def snap(x):
    return int(round(x))


def run(case):
    amount = snap(case.get('amount', 0))
    relation = case.get('relation', 'child')

    if relation == 'spouse':
        cls = 1
        ded_type = 'Spouse'
    elif relation in ('sibling', 'nieceNephew', 'otherRelative', 'unrelated'):
        cls = 2
        ded_type = 'None'
    else:
        cls = 1
        ded_type = 'None'

    params = {
        'value': amount,
        'deductionType': ded_type,
        'year': 2025,
    }
    req_url = URL + '?' + urllib.parse.urlencode(params)

    def get():
        st, b = fetch(req_url, 'GET')
        if st != 200:
            raise FetchError('HTTP %s: %s' % (st, b[:120]))
        return b

    def parse(b):
        data = json.loads(b)
        val_str = data.get('class%d' % cls, '')
        if not val_str:
            return {'4300': 0.0}
        val = float(val_str.replace(' ', '').replace(',', '.'))
        return {'4300': val}

    return cached(ID, dict(params, cls=cls), get, parse)
