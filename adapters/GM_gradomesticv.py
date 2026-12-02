"""The Gambia: GRA domestic VAT calculator (POST https://www.gra.gm/ajax/calculator, calculator_code=domestic-vat).
case_kind supply.
The form carries no tax year (undated).
Standard VAT rate is 15 % on taxable supply (v_3).
Net amount is supplied in v_1 (with VAT Included v_2 unchecked/omitted), and VAT Amount is returned in v_4.
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'GM_gradomesticv'
URL = 'https://www.gra.gm/calculators/domestic-vat'
META = {
    'id': ID,
    'country': 'GM',
    'tax': 'domestic value added tax (GRA domestic VAT calculator)',
    'tax_year': 'undated',
    'model_year': 2025,
    'url': URL,
    'kind': 'html-form',
    'case_kind': 'supply',
    'currency': 'GMD',
    'headings': {'5111': 'v_4 VAT Amount (15 % of net), GMD'},
    'families': [
        {
            'name': 'standard_supply',
            'income_key': 'net',
            'case': {'kind': 'supply', 'good': 'other', 'flags': {'consumptionTaxRegistered': True}},
        },
    ],
    'range': [100, 10000000],
    'step': 1,
    'edges': [],
    'law_urls': [],
    'law_keywords': ['Value Added Tax', 'VAT', 'domestic-vat', '15 per cent'],
}

INPUTS = {
    'v_1 Amount': 'net (amount in GMD)',
    'v_2 VAT Included?': 'omitted (exclusive / net mode)',
    'v_3 VAT Rate': 'hidden 15.0000 % (fixed)',
    'calculator_code': 'domestic-vat (fixed)',
}


def snap(x):
    return int(round(x))


def run(case):
    net_amt = snap(case['net'])
    form = {
        'calculator_code': 'domestic-vat',
        'v_1': '%.2f' % net_amt,
        'v_3': '15.0000',
    }

    def get():
        st, b = fetch('https://www.gra.gm/ajax/calculator', 'POST', form, {'X-Requested-With': 'XMLHttpRequest'})
        if st != 200:
            raise FetchError('HTTP %s' % st)
        return b

    def parse(b):
        d = json.loads(b)
        if not d.get('success'):
            raise FetchError('calculator said: %s' % str(d)[:100])
        return {'5111': float(str(d['vals']['v_4']).replace(',', ''))}

    return cached(ID, {'form': form}, get, parse)
