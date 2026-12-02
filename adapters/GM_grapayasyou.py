"""The Gambia: GRA PAYE calculator (POST https://www.gra.gm/ajax/calculator, calculator_code=pay-as-you-earn-paye-). Kind html-form.
The form carries no tax year (yearless): the judge must treat the year as not established."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'GM_grapayasyou'
META = {
    'id': ID,
    'country': 'GM',
    'tax': 'Pay As You Earn (annual gross salary), GRA personal income tax calculator',
    'tax_year': 'undated',
    'model_year': 2025,
    'url': 'https://www.gra.gm/calculators/pay-as-you-earn-paye-',
    'kind': 'html-form',
    'currency': 'GMD',
    'headings': {'1100': 'v_109 (total annual PAYE)'},
    'families': [{'name': 'employee', 'income_key': 'wages', 'case': {'age': 40}}],
    'range': [20000, 1500000],
    'step': 1,
    'edges': [36000, 46000, 56000, 66000, 76000],
    'law_urls': [],
    'law_keywords': ['Income Tax', 'Schedule', 'resident individual'],
}
INPUTS = {
    'v_96 (annual gross salary)': 'wages (annual)',
    'calculator_code': 'pay-as-you-earn-paye- (fixed)',
    'v_97,v_99,v_101,v_103,v_105,v_107 (hidden bracket rates)': '0,5,10,15,20,25 (the form\'s own hidden values)',
}
RATES = {'v_97': '0.0000', 'v_99': '5.0000', 'v_101': '10.0000', 'v_103': '15.0000', 'v_105': '20.0000', 'v_107': '25.0000'}


def snap(x):
    return int(round(x))


def run(case):
    amt = int(round(case['wages']))
    form = {'calculator_code': 'pay-as-you-earn-paye-', 'v_96': '%d' % amt}
    form.update(RATES)

    def get():
        st, b = fetch('https://www.gra.gm/ajax/calculator', 'POST', form, {'X-Requested-With': 'XMLHttpRequest'})
        if st != 200:
            raise FetchError('HTTP %s' % st)
        return b

    def parse(b):
        d = json.loads(b)
        if not d.get('success'):
            raise FetchError('calculator said: %s' % str(d)[:100])
        return {'1100': float(str(d['vals']['v_109']).replace(',', ''))}

    return cached(ID, {'form': form}, get, parse)
