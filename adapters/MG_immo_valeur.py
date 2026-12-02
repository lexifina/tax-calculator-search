"""Madagascar: DGI Property Valuation & Registration Duty Simulator (immo.impots.mg, 2026).
URL: http://immo.impots.mg/ (Note: HTTPS fails certificate verification on host; HTTP serves official DGI simulator with 2026 base values.)
Live AJAX endpoint: POST http://immo.impots.mg/inc-ajax.php (action=get_base_value&year=2026) returns the 2026 base land value (11,200 MGA/m2).
Client formula (jquery.global.evaluate.pack3.js):
  terrain = base_value * coeff * surface (for standard bare land coeff=1, surface=1 m2: terrain = base_value)
  retained_value = round(max(declared_value, terrain) / 1000) * 1000  (JS toFixed(0))
  de_value = round((retained_value * 0.05) / 10) * 10               (5% Droit d'enregistrement, rounded to 10 MGA)
"""
import os, sys, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'MG_immo_valeur'
URL = 'http://immo.impots.mg/'
AJAX_URL = 'http://immo.impots.mg/inc-ajax.php'

META = {
    'id': ID,
    'country': 'MG',
    'tax': "Droit d'enregistrement immobilier (simulateur DGI)",
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'html-form',
    'case_kind': 'transfer',
    'currency': 'MGA',
    'range': [50_000, 1_000_000_000],
    'headings': {
        '4400': "Droit d'enregistrement immobilier (5% de la valeur retenue, arrondi à 10 Ar)",
    },
    'families': [
        {
            'name': 'property_sale',
            'income_key': 'price',
            'case': {'kind': 'transfer', 'transfer': 'property'},
            'range': [50_000, 1_000_000_000],
        },
    ],
    'step': 1000,
    'edges': [],
    'law_urls': ['http://immo.impots.mg/'],
    'law_keywords': ["droit d'enregistrement", "valeur administrative", "immeuble", "02.02.39"],
    'note': 'Live DGI simulator queries inc-ajax.php for 2026 base value and applies 5% DE on max(declared_value, admin_value) rounded to 1,000 Ar (DE rounded to 10 Ar).',
}

INPUTS = {
    'value_client (Prix déclaré, MGA)': 'price',
    'year': '2026 (fixed)',
    'surface / coeff': '1 m2 bare parcel (coeff 1.0, terrain = base_value)',
}


def snap(x):
    return int(round(x))


def _js_to_fixed0(v):
    return int(math.floor(v + 0.5))


def run(case):
    price = snap(case['price'])
    form = {'action': 'get_base_value', 'year': '2026'}

    def get():
        st, b = fetch(AJAX_URL, 'POST', form, {'X-Requested-With': 'XMLHttpRequest'})
        if st != 200:
            raise FetchError('HTTP %s' % st)
        return b

    def parse(b):
        d = json.loads(b.decode('utf-8', 'replace'))
        if str(d.get('code')) != '1':
            raise FetchError('unexpected response: %s' % str(d)[:120])
        base_val = float(d['content'])
        terrain = base_val * 1.0 * 1.0
        retained = _js_to_fixed0(max(float(price), terrain) / 1000.0) * 1000
        de_val = _js_to_fixed0((retained * 0.05) / 10.0) * 10
        return {'4400': float(de_val)}

    return cached(ID, {'action': 'get_base_value', 'year': '2026'}, get, parse)
