"""Australia (Tasmania): Insurance Duty (Tasmanian Revenue Office calculator).

Official calculator:
  https://www.tro.tas.gov.au/Home/CalculatorInsuranceTax
  Saved in raw/AU_trocalculator/page.html (Build date: 20/08/2026) and portal.calculator.js.

Formulas in portal.calculator.js:
  - General insurance (post-1 Oct 2012 default): 10% of premium paid
  - Temporary / term insurance: 5% of first year's premium
  - Mortgage insurance: 2% of premium paid
  - Life insurance (sum insured):
      <= AUD 2,000: AUD 0.10 per AUD 200 or part thereof
      >  AUD 2,000: AUD 1.00 + AUD 0.20 per AUD 200 or part thereof over AUD 2,000
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fixed as F

ID = 'AU_trocalculator'

META = {
    'id': ID,
    'country': 'AU',
    'tax': 'Tasmania insurance duty',
    'tax_year': '2026',
    'model_year': 2026,
    'kind': 'table',
    'case_kind': 'document',
    'points': True,
    'currency': 'AUD',
    'url': 'https://www.tro.tas.gov.au/Home/CalculatorInsuranceTax',
    'headings': {
        '4400': 'Tasmania insurance duty (Duties Act 2001 Ch. 5)',
    },
    'families': [
        {'name': 'general_insurance', 'income_key': 'amount'},
        {'name': 'temp_insurance', 'income_key': 'amount'},
        {'name': 'mortgage_insurance', 'income_key': 'amount'},
        {'name': 'life_insurance', 'income_key': 'amount'},
    ],
}

INPUTS = {
    'kind': 'document',
    'document': 'insurancePolicy',
    'region': 'TAS',
    'amount': 'premium (general/temp/mortgage) or sum insured (life)',
    'class': 'general | temporary | mortgage | life',
}


def duty_general(n):
    return round(n * 0.10, 2)


def duty_temp(n):
    return round(n * 0.05, 2)


def duty_mortgage(n):
    return round(n * 0.02, 2)


def duty_life(n):
    if n <= 2000:
        return round(math.ceil(n / 200.0) * 0.10, 2)
    return round(1.0 + math.ceil((n - 2000.0) / 200.0) * 0.20, 2)


AMOUNTS = [500, 1000, 2000, 2001, 5000, 10000, 50000]


def points():
    pts = []
    for fam, cls, fn in [
        ('general_insurance', 'general', duty_general),
        ('temp_insurance', 'temporary', duty_temp),
        ('mortgage_insurance', 'mortgage', duty_mortgage),
        ('life_insurance', 'life', duty_life),
    ]:
        for a in AMOUNTS:
            case = {
                'kind': 'document',
                'document': 'insurancePolicy',
                'amount': a,
                'region': 'TAS',
                'class': cls,
            }
            edges = (2000,) if fam == 'life_insurance' else ()
            pts.append(F.pt(fam, case, a, {'4400': fn(a)}, edges=edges))
    return F.number(pts)


run = F.runner(ID, points, raw_name='portal.calculator.js')
