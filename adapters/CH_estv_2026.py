"""Switzerland: ESTV Steuerrechner (swisstaxcalculator.estv.admin.ch), API_calculateDetailedTaxes, Zuerich (8001), employee gross income.
Kind json-api (POST json). 1100 = federal + cantonal + communal income tax (no church, no personal tax); 2100 = AHV/IV/EO + ALV contribution."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _base import cached
from net import fetch, FetchError
ID = 'CH_estv_2026'
URL = 'https://swisstaxcalculator.estv.admin.ch/delegate/ost-integration/v1/lg-proxy/operation/c3b67379_ESTV/API_calculateDetailedTaxes'
META = {'id': ID, 'country': 'CH', 'tax': 'Federal, cantonal and communal income tax and AHV/ALV contributions (ESTV Steuerrechner, Zuerich 8001)',
        'tax_year': '2026', 'model_year': 2026, 'url': 'https://swisstaxcalculator.estv.admin.ch/', 'kind': 'json-api', 'currency': 'CHF',
        'headings': {'1100': 'IncomeTaxFed+IncomeTaxCanton+IncomeTaxCity+PersonalTax', '2100': 'IncomeP1.AIOContribution+ALVContribution+NBUContribution'},
        'families': [{'name': 'single', 'income_key': 'wages', 'case': {'age': 40, 'household': {'chNbuBp': 40}}},
                     {'name': 'married_2_children', 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'children': [6, 11], 'household': {'chNbuBp': 40}}}],
        'range': [20000, 1000000], 'step': 1, 'edges': [],
        'law_urls': [], 'law_keywords': ['Einkommenssteuer', 'Steuertarif', 'Kinderabzug']}
INPUTS = {'Revenue1 (gross employment income)': 'wages', 'Relationship (1 single, 2 married)': 'married', 'Children[].Age': 'children (ages)',
          'Age1': 'age', 'TaxLocationID 800100000': 'Zuerich 8001 (model default municipality)', 'Confession1/2 = 5/0': 'no church tax'}


def snap(x): return int(round(x))


def run(case):
    body = {'SimKey': None, 'TaxYear': int(META['tax_year']), 'TaxLocationID': 800100000,
            'Relationship': 2 if case.get('married') else 1, 'Age1': int(case.get('age', 40)), 'Confession1': 5, 'Confession2': 0,
            'Children': [{'Age': int(a)} for a in case.get('children', [])], 'RevenueType1': 1, 'Revenue1': int(round(case['wages'])),
            'Revenue2': 0, 'RevenueType2': 1, 'Fortune': 0}
    if case.get('married'): body['Age2'] = int(case.get('age', 40))
    def get():
        st, b = fetch(URL, 'POST', body, {'Content-Type': 'application/json', 'Accept': 'application/json'})
        if st != 200: raise FetchError('HTTP %s' % st)
        return b
    def parse(b):
        r = json.loads(b)['response']
        p = r.get('IncomeP1') or {}
        return {'1100': float(r['IncomeTaxFed'] + r['IncomeTaxCanton'] + r['IncomeTaxCity'] + (r.get('PersonalTax') or 0)),
                '2100': float((p.get('AIOContribution') or 0) + (p.get('ALVContribution') or 0) + (p.get('NBUContribution') or 0))}
    return cached(ID, body, get, parse)
