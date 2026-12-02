"""Finland: Vero (Finnish Tax Administration) property transfer tax calculator (varainsiirtoverolaskuri).
case_kind transfer (4400).
Computes transfer tax on real property (fastighet / kiinteistö) at the statutory rate of 3%."""
import os, sys, json, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'FI_veroraknarenf'
URL = 'https://www.vero.fi/api/calculate/assettransfertax'
PAGE_URL = 'https://www.vero.fi/sv/privatpersoner/egendom/overlatelseskatt/raknaren-for-overlatelseskatt/'

META = {
    'id': ID,
    'country': 'FI',
    'tax': 'Finland Vero property transfer tax (varainsiirtovero)',
    'tax_year': '2025',
    'model_year': 2025,
    'url': PAGE_URL,
    'kind': 'json-api',
    'case_kind': 'transfer',
    'currency': 'EUR',
    'headings': {'4400': 'Varainsiirtovero (kiinteistö)'},
    'families': [
        {
            'name': 'real_property',
            'income_key': 'price',
            'case': {
                'kind': 'transfer',
                'transfer': 'property',
                'asset_kind': 'home',
            },
        },
    ],
    'range': [1000, 1000000],
    'step': 100,
    'edges': [1000, 10000, 50000, 100000, 200000, 500000],
    'law_urls': ['https://www.finlex.fi/fi/laki/ajantasa/1996/19960926'],
    'law_keywords': ['Varainsiirtoverolaki', '926/1996', 'kiinteistö', '3 %'],
}

INPUTS = {
    'sellingPrice': 'price (purchases[].price)',
    'taxRate': '3% for real property (fastighet/kiinteistö)',
}


def snap(x):
    return int(round(x))


def run(case):
    price = snap(case.get('price', 0))
    params = {
        'sellingPrice': price,
        'taxRate': 3,
    }
    req_url = URL + '?' + urllib.parse.urlencode(params)

    def get():
        st, b = fetch(req_url, 'GET')
        if st != 200:
            raise FetchError('HTTP %s: %s' % (st, b[:120]))
        return b

    def parse(b):
        data = json.loads(b)
        if 'tax' not in data:
            raise FetchError('no tax in response: %s' % str(data)[:120])
        return {'4400': float(data['tax'])}

    return cached(ID, params, get, parse)
