"""The Gambia: GRA Capital Gains Tax calculator (POST https://www.gra.gm/ajax/calculator).
case_kind transfer (4400).
Form code: 1b7476bc-4803-11ee-9b31-029254d29bb1.
Calculates capital gains tax on consideration received (selling price) / capital gains.
Tax is greater of tax on consideration (5% individual, 10% corporate) and tax on gains (15% individual, 25% corporate).
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'GM_gra1b7476bc4'
URL = 'https://www.gra.gm/calculators/1b7476bc-4803-11ee-9b31-029254d29bb1'
META = {
    'id': ID,
    'country': 'GM',
    'tax': 'capital gains tax (GRA Capital Gains Tax calculator)',
    'tax_year': 'undated',
    'model_year': 2025,
    'url': URL,
    'kind': 'html-form',
    'case_kind': 'transfer',
    'currency': 'GMD',
    'headings': {'4400': 'v_129 Capital Gains Tax Due, GMD'},
    'families': [
        {
            'name': 'individual_transfer',
            'income_key': 'price',
            'case': {'kind': 'transfer', 'transfer': 'property', 'buyer': 'individual', 'asset_kind': 'home'},
        },
        {
            'name': 'corporate_transfer',
            'income_key': 'price',
            'case': {'kind': 'transfer', 'transfer': 'property', 'buyer': 'company', 'asset_kind': 'home'},
        },
    ],
    'range': [1000, 10000000],
    'step': 1,
    'edges': [],
    'law_urls': ['https://www.gra.gm/'],
    'law_keywords': ['Capital Gains Tax', 'Income and Value Added Tax Act', 'Gambian Revenue Authority'],
}

INPUTS = {
    'v_120 Consideration Received': 'price (selling price / consideration in GMD)',
    'v_130 Corporate?': 'buyer == "company" ("1" if corporate, omitted for individual)',
    'v_122 Cost of Acquisition': 'cost (acquisition cost in GMD, default 0)',
    'calculator_code': '1b7476bc-4803-11ee-9b31-029254d29bb1 (fixed)',
}


def snap(x):
    return int(round(x))


def run(case):
    price = snap(case.get('price', 0))
    cost = snap(case.get('cost', 0))
    buyer = case.get('buyer', 'individual')
    form = {
        'calculator_code': '1b7476bc-4803-11ee-9b31-029254d29bb1',
        'v_120': '%.2f' % price,
        'v_122': '%.2f' % cost,
    }
    if buyer == 'company':
        form['v_130'] = '1'

    def get():
        st, b = fetch('https://www.gra.gm/ajax/calculator', 'POST', form, {'X-Requested-With': 'XMLHttpRequest'})
        if st != 200:
            raise FetchError('HTTP %s' % st)
        return b

    def parse(b):
        d = json.loads(b)
        if not d.get('success'):
            raise FetchError('calculator said: %s' % str(d)[:100])
        val = str(d['vals']['v_129']).replace(',', '')
        return {'4400': float(val)}

    return cached(ID, {'form': form}, get, parse)
