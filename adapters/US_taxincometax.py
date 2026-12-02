"""United States (Virginia): Department of Taxation Individual Income Tax Calculator.
URL: https://www.individual.tax.virginia.gov/tools/#/calculators/individualIncome
API: https://www.individual.tax.virginia.gov/tools/api/BusinessApp/api/v1/calculator/incomeTax
Kind: json-api.
Virginia individual income tax brackets under Va. Code § 58.1-320:
  0 - $3,000: 2%
  $3,001 - $5,000: $60 + 3% of excess over $3,000
  $5,001 - $17,000: $120 + 5% of excess over $5,000
  $17,001+: $720 + 5.75% of excess over $17,000
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
from net import fetch, FetchError

ID = 'US_taxincometax'
URL = 'https://www.individual.tax.virginia.gov/tools/#/calculators/individualIncome'
API_URL = 'https://www.individual.tax.virginia.gov/tools/api/BusinessApp/api/v1/calculator/incomeTax'

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Virginia individual income tax calculator',
    'tax_year': '2025',
    'model_year': 2025,
    'url': URL,
    'kind': 'json-api',
    'currency': 'USD',
    'headings': {
        '1100:@state': 'Virginia individual income tax (virginiaTaxAmount)',
    },
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'married': False, 'children': [], 'household': {'state': 'VA'}}},
        {'name': 'married', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [], 'spouse': {'age': 40, 'wages': 0}, 'household': {'state': 'VA'}}},
    ],
    'range': [1000, 150000],
    'step': 100,
    'edges': [3000, 5000, 17000],
    'law_urls': ['https://law.lis.virginia.gov/vacode/title58.1/chapter3/section58.1-320/'],
    'law_keywords': ['taxable income', 'Virginia', 'tax rates'],
}

INPUTS = {
    'virginiaTaxableIncome': 'wages (taxable income under Va. Code § 58.1-320)',
}


def snap(x):
    return int(round(x / 100.0)) * 100


def run(case):
    amt = int(round(case.get('wages', 0) or case.get('pension', 0)))
    key = {'year': META['tax_year'], 'taxable_income': amt}

    def get():
        st, b = fetch(
            API_URL,
            method='POST',
            data={'virginiaTaxableIncome': amt},
            headers={'Content-Type': 'application/json', 'Accept': 'application/json'}
        )
        if st != 200:
            raise FetchError('HTTP %s' % st)
        return b

    def parse(b):
        d = json.loads(b)
        val = float(d.get('virginiaTaxAmount', 0.0))
        return {'1100:@state': val}

    return cached(ID, key, get, parse)
