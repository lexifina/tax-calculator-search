"""United States (Maryland): Comptroller of Maryland Estimated Resident State and Local Income Tax Calculator. Kind html-form."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _base import cached
from net import fetch, FetchError

ID = 'US_marylandtaxes'
URL = 'https://interactive2.marylandtaxes.gov/EstimatedTaxCalculators'
META = {
    'id': ID, 'country': 'US',
    'tax': 'State of Maryland individual income tax (resident state + Baltimore City local income tax)',
    'tax_year': '2025', 'model_year': 2025, 'url': URL, 'kind': 'html-form', 'currency': 'USD',
    'headings': {'1100:@state': '10. Total 2025 Maryland and local income tax (state line 8 + Baltimore City local line 9)'},
    'families': [
        {'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'household': {'state': 'MD', 'county': 'Baltimore City'}}},
        {'name': 'married_2c', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [8, 12], 'spouse': {'age': 40, 'wages': 0}, 'household': {'state': 'MD', 'county': 'Baltimore City'}}},
        {'name': 'senior_68', 'income_key': 'wages', 'case': {'age': 68, 'household': {'state': 'MD', 'county': 'Baltimore City'}}},
    ],
    'range': [5000, 400000], 'step': 1, 'edges': [15000, 50000, 100000, 125000, 150000, 250000],
    'law_urls': ['https://mgaleg.maryland.gov/mgawebsite/Laws/StatuteText?article=gtg&section=10-105'],
    'law_keywords': ['Maryland', 'Tax-General', '10-105', '10-211', 'local income tax'],
}
INPUTS = {
    'TaxYear': 'TaxYear2025 (fixed)',
    'CalculatorSelection': 'Resident (fixed)',
    'FilingStatusSelection': 'MarriedFilingJointly if married else Single',
    'EstimatedFAGI': 'wages + spouse.wages + pension + selfEmployment (annual whole USD)',
    'DeductionTypeSelection': 'Standard (fixed)',
    'RegularNumOfExemptions': 'TwoExempt if married else OneExempt',
    'AdditionalNumOfExemptions': 'age >= 65 count (ZeroExempt / OneExempt / TwoExempt)',
    'NumberOfDependentsUnder65': 'len(children)',
    'CountySelection': 'BaltimoreCity (fixed)',
}

_EXEMPT = {0: 'ZeroExempt', 1: 'OneExempt', 2: 'TwoExempt', 3: 'ThreeExempt', 4: 'FourExempt'}


def snap(x):
    return int(round(x))


def run(case):
    sp = case.get('spouse') or {}
    fagi = int(round(
        (case.get('wages') or 0) + (case.get('pension') or 0) + (case.get('selfEmployment') or 0)
        + (sp.get('wages') or 0) + (sp.get('pension') or 0) + (sp.get('selfEmployment') or 0)
    ))
    married = bool(case.get('married', False))
    age = int(case.get('age', 40))
    sp_age = int(sp.get('age', age)) if married else 0
    add_ex = (1 if age >= 65 else 0) + (1 if (married and sp_age >= 65) else 0)
    deps = len(case.get('children') or [])
    form = {
        'TaxYear': 'TaxYear2025',
        'CalculatorSelection': 'Resident',
        'FilingStatusSelection': 'MarriedFilingJointly' if married else 'Single',
        'EstimatedFAGI': str(fagi),
        'NonMarylandIncomeAmount': '0',
        'AdditionsAmount': '0',
        'SubtractionsAmount': '0',
        'DeductionTypeSelection': 'Standard',
        'ItemizedDeductionAmount': '0',
        'RegularNumOfExemptions': 'TwoExempt' if married else 'OneExempt',
        'AdditionalNumOfExemptions': _EXEMPT.get(add_ex, 'ZeroExempt'),
        'NumberOfDependentsUnder65': str(deps),
        'NumberOfDependents65OrOver': '0',
        'CountySelection': 'BaltimoreCity',
        'MarylandTaxAlreadyPaid': '0',
        'TaxPaidToOtherState': '0',
        'BusinessCredits': '0',
    }

    def get():
        st, b = fetch(URL, 'POST', form)
        if st != 200:
            raise FetchError('HTTP %s' % st)
        return b

    def parse(b):
        html = b.decode('utf-8', 'replace')
        # 30 Nov 20:25 (consistency pilot b20): the calculator prints a negative total (refundable credits above the tax) in accounting
        # parentheses, e.g. ($368.00); the old pattern dropped them and read -368 as +368
        m = re.search(r'10\.Total 2025 Maryland and local income tax.*?(\(?)\$([0-9,]+\.\d{2})(\)?)', html, re.S)
        if not m:
            raise FetchError('missing line 10 total tax in response')
        v = float(m.group(2).replace(',', ''))
        return {'1100:@state': -v if (m.group(1) == '(' and m.group(3) == ')') else v}

    return cached(ID, {'form': form}, get, parse)
