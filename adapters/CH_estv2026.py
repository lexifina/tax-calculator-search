"""Switzerland: ESTV Steuerrechner 2026 (swisstaxcalculator.estv.admin.ch), API_calculateDetailedTaxes, 7 canton capitals, employee gross income.
Kind json-api (POST json). 1100 = federal + cantonal + communal income tax (no church, no personal tax); 2100 = AHV/IV/EO + ALV contribution."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _base import cached
from net import fetch, FetchError
ID = 'CH_estv2026'
URL = 'https://swisstaxcalculator.estv.admin.ch/delegate/ost-integration/v1/lg-proxy/operation/c3b67379_ESTV/API_calculateDetailedTaxes'
CANTON_LOC = {
    'BE': 300000000,  # 3000 Bern
    'AG': 500000000,  # 5000 Aarau
    'SG': 900000000,  # 9000 St. Gallen
    'BS': 400000000,  # 4000 Basel
    'TG': 850000000,  # 8500 Frauenfeld
    'SO': 450000000,  # 4500 Solothurn
    'GR': 700000000,  # 7000 Chur
}
FAMILIES = []
for cc in ('BE', 'AG', 'SG', 'BS', 'TG', 'SO', 'GR'):
    FAMILIES.append({'name': '%s_single' % cc, 'income_key': 'wages', 'case': {'age': 40, 'household': {'region': cc}}})
    FAMILIES.append({'name': '%s_married' % cc, 'income_key': 'wages', 'case': {'age': 40, 'married': True, 'household': {'region': cc}}})

META = {'id': ID, 'country': 'CH', 'tax': 'Federal, cantonal and communal income tax and AHV/ALV contributions (ESTV Steuerrechner 2026, 7 canton capitals)',
        'tax_year': '2026', 'model_year': 2026, 'url': 'https://swisstaxcalculator.estv.admin.ch/', 'kind': 'json-api', 'currency': 'CHF',
        'headings': {'1100': 'IncomeTaxFed+IncomeTaxCanton+IncomeTaxCity', '2100': 'IncomeP1.AIOContribution+ALVContribution'},
        'families': FAMILIES,
        'range': [20000, 1000000], 'step': 1, 'edges': [],
        'law_urls': [], 'law_keywords': ['Einkommenssteuer', 'Steuertarif', 'Staats- und Gemeindesteuer']}
INPUTS = {'Revenue1 (gross employment income)': 'wages', 'Relationship (1 single, 2 married)': 'married', 'Children[].Age': 'children (ages)',
          'Age1': 'age', 'TaxLocationID': 'capital city of household.region (BE/AG/SG/BS/TG/SO/GR)', 'Confession1/2 = 5/0': 'no church tax'}


def snap(x): return int(round(x))


def run(case):
    cc = (case.get('household') or {}).get('region', 'BE')
    loc = CANTON_LOC[cc]
    body = {'SimKey': None, 'TaxYear': 2026, 'TaxLocationID': loc,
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
        return {'1100': float(r['IncomeTaxFed'] + r['IncomeTaxCanton'] + r['IncomeTaxCity']),
                '2100': float((p.get('AIOContribution') or 0) + (p.get('ALVContribution') or 0))}
    return cached(ID, body, get, parse)
