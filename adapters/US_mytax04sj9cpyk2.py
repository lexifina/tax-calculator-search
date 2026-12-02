"""United States (Missouri): Missouri Department of Revenue Individual Income Tax Calculator. Kind html-form."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _base import cached
from net import fetch, FetchError

ID = 'US_mytax04sj9cpyk2'
URL = 'https://mytax.mo.gov/rptp/portal/home/indiv-income-tax-calculator/!ut/p/z1/04_Sj9CPykssy0xPLMnMz0vMAfIjo8zi_QNMHD2c3Q38_T3MDQwCA4OMLcx9jIwMDAz0w8EKDHAARwP9KGL041EQhd_4cP0osBJjCwNndw8DIy_30GAjA0d_x1CTMEcvIMsEqgCPGQW5oREGmY6KAKcKuN8!/dz/d5/L2dBISEvZ0FBIS9nQSEh/p0/IZ7_OP4AHCG0OOH700QQR387L220G0=CZ6_OP4AHCG0OOH700QQR387L22000=NJcalculateIndividualIncomeTax=/'
META = {
    'id': ID, 'country': 'US',
    'tax': 'State of Missouri individual income tax (MO Form MO-1040 line 28)',
    'tax_year': '2025', 'model_year': 2025, 'url': URL, 'kind': 'html-form', 'currency': 'USD',
    'headings': {'1100:@state': 'Missouri state individual income tax'},
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'household': {'state': 'MO'}}},
        {'name': 'married_2c', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [8, 12], 'spouse': {'age': 40, 'wages': 0}, 'household': {'state': 'MO'}}},
        {'name': 'senior_68', 'income_key': 'wages', 'case': {'age': 68, 'household': {'state': 'MO'}}},
    ],
    'range': [5000, 300000], 'step': 1, 'edges': [1307, 2614, 3921, 5228, 6535, 7842, 9149, 10000, 50000, 100000],
    'law_urls': ['https://revisor.mo.gov/main/OneSection.aspx?section=143.011'],
    'law_keywords': ['Missouri', 'Revised Statutes', '143.011', 'taxable income', 'individual income tax'],
}
INPUTS = {
    'taxYear': '2025 (fixed)',
    'yourTaxableIncome': 'wages + pension + selfEmployment (annual whole USD)',
    'yourSpouseIncome': 'spouse wages + pension + selfEmployment if married else empty',
}


def snap(x):
    return int(round(x))


def _parse_amount(s):
    if not s:
        return 0.0
    cleaned = re.sub(r'[^\d.]', '', s)
    return float(cleaned) if cleaned else 0.0


def run(case):
    sp = case.get('spouse') or {}
    y_inc = int(round(
        (case.get('wages') or 0) + (case.get('pension') or 0) + (case.get('selfEmployment') or 0)
    ))
    sp_inc = int(round(
        (sp.get('wages') or 0) + (sp.get('pension') or 0) + (sp.get('selfEmployment') or 0)
    )) if case.get('married') else 0

    form = {
        'taxYear': '2025',
        'yourTaxableIncome': str(y_inc),
        'yourSpouseIncome': str(sp_inc) if sp_inc > 0 else '',
    }
    headers = {
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'X-Requested-With': 'XMLHttpRequest',
        'Referer': 'https://mytax.mo.gov/rptp/portal/home/indiv-income-tax-calculator/',
    }

    def get():
        st, b = fetch(URL, 'POST', form, headers=headers)
        if st != 200:
            raise FetchError('HTTP %s' % st)
        return b

    def parse(b):
        try:
            data = json.loads(b.decode('utf-8'))
        except Exception as e:
            raise FetchError('JSON decode error: %s' % e)
        if data.get('responseCode') != '0':
            raise FetchError('responseCode %s: %s' % (data.get('responseCode'), data.get('errMsg')))
        ytax = _parse_amount(data.get('yourTax'))
        sptax = _parse_amount(data.get('yourSpouseTax'))
        return {'1100:@state': ytax + sptax}

    return cached(ID, {'form': form}, get, parse)
