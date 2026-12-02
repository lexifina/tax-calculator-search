"""United States (Virginia): Virginia Department of Taxation Employer Withholding Calculator. Kind json-api."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _base import cached
from net import fetch, FetchError

ID = 'US_businesstools'
URL = 'https://www.business.tax.virginia.gov/tools/#/calculators/employerWithholding'
API_URL = 'https://www.business.tax.virginia.gov/tools/api/BusinessApp/api/v1/calculator/withholding'

META = {
    'id': ID,
    'country': 'US',
    'tax': 'Virginia state wage withholding tax (Code of Virginia §§ 58.1-320, 58.1-460 et seq.)',
    'tax_year': '2025',
    'model_year': 2025,
    'url': URL,
    'kind': 'json-api',
    'currency': 'USD',
    'headings': {'1100:@state': 'Virginia state income tax withholding (annualized)'},
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'household': {'state': 'VA'}}},
        {'name': 'married_2c', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [8, 12], 'spouse': {'age': 40, 'wages': 0}, 'household': {'state': 'VA'}}},
        {'name': 'senior_68', 'income_key': 'wages', 'case': {'age': 68, 'household': {'state': 'VA'}}},
    ],
    'range': [5000, 400000],
    'step': 1,
    'edges': [9680, 12680, 14680, 26680, 50000, 100000],
    'law_urls': [
        'https://law.lis.virginia.gov/vacode/title58.1/chapter3/section58.1-320/',
        'https://law.lis.virginia.gov/vacode/title58.1/chapter3/section58.1-461/',
    ],
    'law_keywords': ['Virginia', 'Code of Virginia', '58.1-320', '58.1-460', 'withholding'],
}

INPUTS = {
    'payPeriod': 'MONTHLY (wages / 12)',
    'personalExemptions': '1 + (1 if married else 0) + len(children)',
    'ageBlindExemptions': '(1 if age >= 65 else 0) + (1 if married and spouse.age >= 65 else 0)',
    'grossWagesForPayPeriod': 'round(wages / 12, 2)',
}


def snap(x):
    return int(round(x))


def run(case):
    wages = float(case.get('wages') or 0)
    sp = case.get('spouse') or {}
    married = bool(case.get('married', False))
    age = int(case.get('age', 40))
    sp_age = int(sp.get('age', age)) if married else 0
    deps = len(case.get('children') or [])

    personal = (2 if married else 1) + deps
    age_blind = (1 if age >= 65 else 0) + (1 if (married and sp_age >= 65) else 0)
    monthly_gross = round(wages / 12.0, 2)

    payload = {
        'ageBlindExemptions': str(age_blind),
        'grossWagesForPayPeriod': monthly_gross,
        'payPeriod': 'MONTHLY',
        'personalExemptions': str(personal),
    }
    headers = {
        'Content-Type': 'application/json',
        'Referer': URL,
        'Accept': 'application/json, text/plain, */*',
    }

    def get():
        st, b = fetch(API_URL, 'POST', payload, headers=headers)
        if st != 200:
            raise FetchError(f'HTTP {st}: {b[:200]}')
        return b

    def parse(b):
        data = json.loads(b.decode('utf-8'))
        wh_monthly = float(data.get('withholdingForPayPeriod', 0.0))
        return {'1100:@state': round(wh_monthly * 12.0, 2)}

    return cached(ID, {'payload': payload}, get, parse)
