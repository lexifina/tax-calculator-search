"""Finland: Vero (Finnish Tax Administration) gift tax calculator (lahjaverolaskuri / gåvoskatteräknaren).
case_kind transfer (4300).
Computes gift tax for Class 1 (close relatives: child, spouse, parent, etc.) and Class 2 (other relatives: siblings, etc.)."""
import os, sys, json, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'FI_verogifttaxc_2026'
URL = 'https://www.vero.fi/api/calculate/gifttax'
PAGE_URL = 'https://www.vero.fi/en/individuals/property/gifts/gift-tax-calculator/'

META = {
    'id': ID,
    'country': 'FI',
    'tax': 'Finland Vero gift tax (lahjavero / gåvoskatt)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': PAGE_URL,
    'kind': 'json-api',
    'case_kind': 'transfer',
    'currency': 'EUR',
    'headings': {'4300': 'Lahjavero (Gift tax, EUR)'},
    'families': [
        {
            'name': 'child_class1',
            'income_key': 'amount',
            'case': {
                'kind': 'transfer',
                'transfer': 'gift',
                'relation': 'child',
                'asset_kind': 'other',
                'date': '2026-06-01',
            },
        },
        {
            'name': 'sibling_class2',
            'income_key': 'amount',
            'case': {
                'kind': 'transfer',
                'transfer': 'gift',
                'relation': 'sibling',
                'asset_kind': 'other',
                'date': '2026-06-01',
            },
        },
        {
            'name': 'spouse_class1',
            'income_key': 'amount',
            'case': {
                'kind': 'transfer',
                'transfer': 'gift',
                'relation': 'spouse',
                'asset_kind': 'other',
                'date': '2026-06-01',
            },
        },
    ],
    'range': [5000, 2000000],
    'step': 5000,
    'edges': [5000, 25000, 55000, 200000, 1000000],
    'law_urls': ['https://www.finlex.fi/fi/laki/ajantasa/1940/19400378'],
    'law_keywords': ['Perintö- ja lahjaverolaki', '378/1940', 'lahjavero', 'veroluokka'],
}

INPUTS = {
    'value': 'amount (value of gift in EUR)',
    'year': '2026 (tax year)',
    'relation': 'relation (child, spouse: Class 1; sibling, other: Class 2)',
}


def snap(x):
    return int(round(x))


def run(case):
    amount = snap(case.get('amount', 0))
    relation = case.get('relation', 'child')

    if relation in ('sibling', 'nieceNephew', 'otherRelative', 'unrelated'):
        cls = 2
    else:
        cls = 1

    params = {
        'value': amount,
        'year': 2026,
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
