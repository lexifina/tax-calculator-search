"""The Gambia: GRA personal income tax calculator (POST https://www.gra.gm/ajax/calculator, calculator_code=personal-income-tax).
case_kind company.
The form carries no tax year (yearless): the judge must treat the year as not established.
Personal income tax charged on the earnings of individual businesses (sole proprietorships and enterprise owners).
Profit tax rate 27 % of chargeable income, turnover tax 1 % (audited) or 2 % (unaudited) of turnover;
the form's 'Tax Liability' (v_87) is the larger of the two.
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'GM_grapersonali'
URL = 'https://www.gra.gm/calculators/personal-income-tax'
META = {
    'id': ID,
    'country': 'GM',
    'tax': 'personal income tax on business earnings (GRA calculator: profit tax 27 % or turnover tax 1-2 %)',
    'tax_year': 'undated',
    'model_year': 2025,
    'url': URL,
    'kind': 'html-form',
    'case_kind': 'company',
    'currency': 'GMD',
    'headings': {'1200': 'v_87 Tax Liability (larger of tax on profit v_84 and tax on turnover v_86), GMD'},
    'families': [
        # profit swept at a FIXED turnover: the profit tax (27 % of profit) and the turnover tax (1 % or 2 % of turnover) cross at profit = turnover / 27 (audited) or turnover / 13.5 (unaudited)
        {'name': 'audited_T1m', 'income_key': 'profit', 'range': [5000, 1000000], 'case': {'kind': 'company', 'turnover': 1000000, 'audited': True}},
        {'name': 'audited_T100m', 'income_key': 'profit', 'range': [500000, 100000000], 'case': {'kind': 'company', 'turnover': 100000000, 'audited': True}},
        {'name': 'unaudited_T1m', 'income_key': 'profit', 'range': [5000, 1000000], 'case': {'kind': 'company', 'turnover': 1000000, 'audited': False}},
        {'name': 'audited_margin20pct', 'income_key': 'profit', 'case': {'kind': 'company', 'turnover_mult': 5, 'audited': True}},
    ],
    'range': [5000, 20000000],
    'step': 1,
    'edges': [],
    'law_urls': [],
    'law_keywords': ['Income and Sales Tax', 'turnover tax', 'sole proprietorship', 'personal income tax', 'rate of tax'],
}

INPUTS = {
    'v_51 Business Revenue': 'turnover (= profit x turnover_mult)',
    'v_59 Operating Expenses': 'turnover - profit',
    'v_112 Audited Account?': 'case.audited (the model assumes audited accounts and has no key for it)',
    'v_83, v_85 (hidden rates 27 / 2 %)': 'the form\'s own hidden values',
    'calculator_code': 'personal-income-tax (fixed)',
}
RATES = {'v_83': '27.0000', 'v_85': '2.0000'}


def snap(x):
    return int(round(x))


def run(case):
    profit = snap(case['profit'])
    turnover = snap(case['turnover'] if 'turnover' in case else profit * case.get('turnover_mult', 1))
    form = {
        'calculator_code': 'personal-income-tax',
        'v_51': '%d' % turnover,
        'v_59': '%d' % max(0, turnover - profit),
    }
    if case.get('audited', True):
        form['v_112'] = '1'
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
        return {'1200': float(str(d['vals']['v_87']).replace(',', ''))}

    return cached(ID, {'form': form}, get, parse)
