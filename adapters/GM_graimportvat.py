"""The Gambia: GRA import VAT calculator (POST https://www.gra.gm/ajax/calculator, calculator_code=import-vat).
case_kind supply.
The form carries no tax year (undated).
Standard VAT rate is 15 % on taxable import value (CIF + duty + excise + other charges).
With duty, excise, and other charges set to 0, import value = CIF amount (v_7).
VAT Amount is returned in v_13.
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'GM_graimportvat'
URL = 'https://www.gra.gm/calculators/import-vat'
META = {
    'id': ID,
    'country': 'GM',
    'tax': 'import value added tax (GRA import VAT calculator)',
    'tax_year': 'undated',
    'model_year': 2025,
    'url': URL,
    'kind': 'html-form',
    'case_kind': 'supply',
    'currency': 'GMD',
    'headings': {'5111': 'v_13 VAT Amount (15 % of import value), GMD'},
    'families': [
        {
            'name': 'standard_cif',
            'income_key': 'net',
            'case': {'kind': 'supply', 'good': 'other', 'flags': {'consumptionTaxRegistered': True}},
        },
    ],
    'range': [100, 10000000],
    'step': 1,
    'edges': [],
    'law_urls': [],
    'law_keywords': ['Value Added Tax', 'VAT', 'import-vat', '15 per cent'],
}

INPUTS = {
    'v_7 CIF Amount': 'net (CIF value in GMD)',
    'v_8 Import Duty': '0.00',
    'v_9 Excise Tax': '0.00',
    'v_10 Other Fiscal Charges Payable': '0.00',
    'v_12 VAT Rate': 'hidden 15.0000 % (fixed)',
    'calculator_code': 'import-vat (fixed)',
}


def snap(x):
    return int(round(x))


def run(case):
    net_amt = snap(case['net'])
    form = {
        'calculator_code': 'import-vat',
        'v_7': '%.2f' % net_amt,
        'v_8': '0.00',
        'v_9': '0.00',
        'v_10': '0.00',
        'v_12': '15.0000',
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
        return {'5111': float(str(d['vals']['v_13']).replace(',', ''))}

    return cached(ID, {'form': form}, get, parse)
