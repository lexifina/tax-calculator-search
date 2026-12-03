"""Canada (Saskatchewan / City of Regina): 2026 Property Tax Estimator.

Live JSON POST API:
  https://propertysearch.regina.ca/Home/CalculateAssessment
Page:
  https://propertysearch.regina.ca/Calculator
Official 2026 rates & methodology:
  https://www.regina.ca/home-property/residential-property-tax/How-Property-Taxes-are-Calculated/
  https://www.saskatchewan.ca/residents/taxes-and-investments/property-taxes/education-property-tax-system
Heading 4100 (recurrent taxes on immovable property; model gap).
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _base import cached
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from net import fetch, FetchError

ID = 'CA_regina_a128'
URL = 'https://propertysearch.regina.ca/Calculator'
API_URL = 'https://propertysearch.regina.ca/Home/CalculateAssessment'

CLASSES = [
    ('residential', 'RESI', 'RESIDENTIAL', [200_000, 350_000, 500_000, 1_000_000]),
    ('multi_residential', 'MRES', 'MULTI-RESIDENTIAL', [500_000, 1_000_000, 2_000_000, 5_000_000]),
    ('commercial', 'COMM', 'COMMERCIAL', [500_000, 1_000_000, 2_000_000, 5_000_000]),
]

META = {
    'id': ID,
    'country': 'CA',
    'tax': 'City of Regina 2026 Property Tax (Municipal + Library + Saskatchewan Education)',
    'tax_year': '2026',
    'model_year': 2026,
    'url': URL,
    'kind': 'json-api',
    'case_kind': 'household',
    'currency': 'CAD',
    'points': True,
    'headings': {
        '4100': 'Total annual municipal, library, and education property tax (CAD)',
    },
    'families': [{'name': fam} for fam, _, _, _ in CLASSES],
    'edges': [],
    'law_urls': [
        'https://www.regina.ca/home-property/residential-property-tax/How-Property-Taxes-are-Calculated/',
        'https://www.saskatchewan.ca/residents/taxes-and-investments/property-taxes/education-property-tax-system',
    ],
    'law_keywords': ['Mill Rates for 2026', 'Mill Rate Factors for 2026', '12.25600', '1.08613', '4.27000', '6.37000'],
}

INPUTS = {
    'mcl_code': 'property class code (RESI, MRES, COMM)',
    'mcl_desc': 'property class description',
    'amount': 'assessed property value (CAD)',
}


def points():
    pts = []
    for fam, code, desc, vals in CLASSES:
        for amt in vals:
            case = {
                'wages': amt,
                'household': {'region': 'Saskatchewan', 'municipality': 'Regina'},
                'extra': {
                    'mcl_code': code,
                    'mcl_desc': desc,
                    'amount': amt,
                },
            }
            pts.append({'family': fam, 'case': case, 'amount': amt, 'edges': []})
    return pts


def run(case):
    ex = case.get('extra') or {}
    code = ex.get('mcl_code', 'RESI')
    desc = ex.get('mcl_desc', 'RESIDENTIAL')
    amt = int(round(ex.get('amount', case.get('wages', 0))))
    form = {'mcl_code': code, 'mcl_desc': desc, 'amount': str(amt)}

    def get():
        st, b = fetch(API_URL, 'POST', form)
        if st != 200:
            raise FetchError('HTTP %s' % st)
        return b

    def parse(b):
        d = json.loads(b.decode('utf-8'))
        pct = float(d['percentOf']['percent_of'])
        taxable_raw = round(amt * pct / 100.0)
        taxable = (int(taxable_raw / 100) * 100) if taxable_raw > 100 else taxable_raw
        rates = {r['let_code']: float(r['tax_rate']) for r in d['taxRate']['Value']}
        muni = math.floor(rates['MUNI'] * taxable * 100.0) / 100.0
        lib = math.floor(rates['LIBRARY'] * taxable * 100.0) / 100.0
        sch = math.floor(rates['SCHOOL'] * taxable * 100.0) / 100.0
        total = math.floor((muni + lib + sch) * 100.0 + 1e-9) / 100.0
        return {'4100': round(total, 2)}

    return cached(ID, form, get, parse)
