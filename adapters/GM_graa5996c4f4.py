"""The Gambia: GRA Rental Income Tax calculator (POST https://www.gra.gm/ajax/calculator).
Calculator code: a5996c4f-4824-11ee-9b31-029254d29bb1.
Calculates rental income tax (OECD 1100) on gross rent received:
- Residential rental property: 8% flat rate (v_132 unchecked/omitted).
- Commercial rental property: 15% flat rate (v_132 checked = "1").
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'GM_graa5996c4f4'
URL = 'https://www.gra.gm/calculators/a5996c4f-4824-11ee-9b31-029254d29bb1'
META = {
    'id': ID,
    'country': 'GM',
    'tax': 'rental income tax (GRA Rental Income Tax calculator)',
    'tax_year': 'undated',
    'model_year': 2025,
    'url': URL,
    'kind': 'html-form',
    'case_kind': 'household',
    'currency': 'GMD',
    'headings': {'1100': 'v_133 Tax Due (8 % residential, 15 % commercial), GMD'},
    'families': [
        {
            'name': 'residential_rental',
            'income_key': 'rentalIncome',
            'case': {'kind': 'household', 'property_type': 'residential'},
        },
        {
            'name': 'commercial_rental',
            'income_key': 'rentalIncome',
            'case': {'kind': 'household', 'property_type': 'commercial'},
        },
    ],
    'range': [1000, 10000000],
    'step': 100,
    'edges': [],
    'law_urls': ['https://www.gra.gm/'],
    'law_keywords': ['Rental Income Tax', 'Income and Value Added Tax Act 2012', 'The Gambia Revenue Authority'],
}

INPUTS = {
    'v_131 Gross Rent Received': 'rentalIncome (gross rental income in GMD)',
    'v_132 Commercial': 'property_type == "commercial" ("1" if commercial, omitted if residential)',
    'calculator_code': 'a5996c4f-4824-11ee-9b31-029254d29bb1 (fixed)',
}


def snap(x):
    return int(round(x))


def run(case):
    rent = snap(case.get('rentalIncome', case.get('wages', 0)))
    prop_type = case.get('property_type', 'residential')
    form = {
        'calculator_code': 'a5996c4f-4824-11ee-9b31-029254d29bb1',
        'v_131': '%.2f' % rent,
    }
    if prop_type == 'commercial':
        form['v_132'] = '1'

    def get():
        st, b = fetch('https://www.gra.gm/ajax/calculator', 'POST', form, {'X-Requested-With': 'XMLHttpRequest'})
        if st != 200:
            raise FetchError('HTTP %s' % st)
        return b

    def parse(b):
        d = json.loads(b)
        if not d.get('success'):
            raise FetchError('calculator said: %s' % str(d)[:100])
        val = str(d['vals']['v_133']).replace(',', '')
        return {'1100': float(val)}

    return cached(ID, {'form': form}, get, parse)
